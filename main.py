"""
抖音视频下载器 - Web服务主入口
基于FastAPI构建
"""
import os
import asyncio
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, HttpUrl

from app.douyin_parser import DouyinParser
from app.downloader import VideoDownloader


# 创建FastAPI应用
app = FastAPI(
    title="抖音视频下载器",
    description="输入抖音分享链接，下载高清无水印视频",
    version="1.0.0"
)

# 挂载静态文件
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=str(current_dir / "static")), name="static")

# 模板引擎
templates = Jinja2Templates(directory=str(current_dir / "templates"))

# 下载目录
DOWNLOAD_DIR = current_dir / "downloads"
DOWNLOAD_DIR.mkdir(exist_ok=True)


# 数据模型
class VideoUrlRequest(BaseModel):
    url: str


class DownloadRequest(BaseModel):
    video_url: str
    filename: Optional[str] = None


# 存储下载进度（简单实现，生产环境建议使用Redis）
download_progress = {}


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """首页"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/parse")
async def parse_video(request: VideoUrlRequest):
    """
    解析抖音视频链接
    返回视频信息和无水印下载链接
    """
    try:
        parser = DouyinParser()
        result = parser.parse_url(request.url)
        
        if not result.get('success'):
            raise HTTPException(status_code=400, detail=result.get('error', '解析失败'))
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


@app.post("/api/download")
async def download_video(request: DownloadRequest, background_tasks: BackgroundTasks):
    """
    下载视频到服务器
    """
    try:
        downloader = VideoDownloader(str(DOWNLOAD_DIR))
        
        # 异步下载
        result = await downloader.download(
            url=request.video_url,
            filename=request.filename
        )
        
        if not result.get('success'):
            raise HTTPException(status_code=400, detail=result.get('error', '下载失败'))
        
        return {
            'success': True,
            'message': '下载成功',
            'data': {
                'filename': result['filename'],
                'size': result['size_human'],
                'download_url': f'/api/file/{result["filename"]}'
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"下载失败: {str(e)}")


@app.get("/api/file/{filename}")
async def get_file(filename: str):
    """
    获取下载的视频文件
    """
    file_path = DOWNLOAD_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")
    
    return FileResponse(
        path=str(file_path),
        filename=filename,
        media_type='video/mp4'
    )


@app.get("/api/files")
async def list_files():
    """
    列出已下载的文件
    """
    try:
        downloader = VideoDownloader(str(DOWNLOAD_DIR))
        files = downloader.list_downloaded_files()
        
        return {
            'success': True,
            'data': files
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取文件列表失败: {str(e)}")


@app.delete("/api/file/{filename}")
async def delete_file(filename: str):
    """
    删除下载的视频文件
    """
    try:
        file_path = DOWNLOAD_DIR / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="文件不存在")
        
        # 安全检查：确保文件在downloads目录内
        try:
            file_path.relative_to(DOWNLOAD_DIR)
        except ValueError:
            raise HTTPException(status_code=403, detail="非法文件路径")
        
        file_path.unlink()
        
        return {
            'success': True,
            'message': '文件已删除'
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除失败: {str(e)}")


@app.get("/api/health")
async def health_check():
    """健康检查接口"""
    return {
        'status': 'ok',
        'service': 'douyin-downloader',
        'version': '1.0.0'
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)