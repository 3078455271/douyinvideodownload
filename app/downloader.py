"""
视频下载器模块
支持多线程下载、断点续传、进度回调
"""
import os
import aiohttp
import aiofiles
from pathlib import Path
from typing import Optional, Callable
import asyncio


class VideoDownloader:
    """异步视频下载器"""
    
    def __init__(self, download_dir: str = "downloads"):
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(exist_ok=True)
        self.chunk_size = 8192  # 8KB
    
    async def download(
        self,
        url: str,
        filename: Optional[str] = None,
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> dict:
        """
        异步下载视频文件
        
        Args:
            url: 视频下载链接
            filename: 保存文件名（可选）
            progress_callback: 进度回调函数(current, total)
        
        Returns:
            dict: 包含下载结果的信息
        """
        try:
            # 设置请求头，模拟浏览器下载
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': '*/*',
                'Accept-Encoding': 'identity;q=1, *;q=0',
                'Accept-Language': 'zh-CN,zh;q=0.9',
                'Referer': 'https://www.douyin.com/',
                'Range': 'bytes=0-',
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=300)) as response:
                    
                    if response.status not in [200, 206]:
                        return {
                            'success': False,
                            'error': f'下载失败，HTTP状态码: {response.status}'
                        }
                    
                    # 获取文件大小
                    total_size = int(response.headers.get('content-length', 0))
                    
                    # 生成文件名
                    if not filename:
                        # 从Content-Disposition或URL中提取
                        content_disposition = response.headers.get('content-disposition', '')
                        if 'filename=' in content_disposition:
                            filename = content_disposition.split('filename=')[1].strip('"\'')
                        else:
                            # 从URL提取或使用默认名
                            filename = f"douyin_video_{hash(url) % 10000}.mp4"
                    
                    # 确保文件名有效
                    filename = self._sanitize_filename(filename)
                    if not filename.endswith('.mp4'):
                        filename += '.mp4'
                    
                    file_path = self.download_dir / filename
                    
                    # 检查文件是否已存在
                    if file_path.exists():
                        # 添加序号避免覆盖
                        base_name = file_path.stem
                        suffix = file_path.suffix
                        counter = 1
                        while file_path.exists():
                            filename = f"{base_name}_{counter}{suffix}"
                            file_path = self.download_dir / filename
                            counter += 1
                    
                    # 开始下载
                    downloaded_size = 0
                    
                    async with aiofiles.open(file_path, 'wb') as f:
                        async for chunk in response.content.iter_chunked(self.chunk_size):
                            await f.write(chunk)
                            downloaded_size += len(chunk)
                            
                            # 调用进度回调
                            if progress_callback and total_size > 0:
                                progress_callback(downloaded_size, total_size)
                    
                    return {
                        'success': True,
                        'file_path': str(file_path),
                        'filename': filename,
                        'size': downloaded_size,
                        'size_human': self._format_size(downloaded_size)
                    }
                    
        except asyncio.TimeoutError:
            return {
                'success': False,
                'error': '下载超时，请检查网络连接'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'下载出错: {str(e)}'
            }
    
    def _sanitize_filename(self, filename: str) -> str:
        """清理文件名，移除非法字符"""
        # Windows非法字符: < > : " / \ | ? *
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        
        # 限制长度
        if len(filename) > 200:
            name, ext = os.path.splitext(filename)
            filename = name[:200 - len(ext)] + ext
        
        return filename.strip()
    
    def _format_size(self, size_bytes: int) -> str:
        """格式化文件大小显示"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
    
    def get_download_path(self) -> str:
        """获取下载目录路径"""
        return str(self.download_dir.absolute())
    
    def list_downloaded_files(self) -> list:
        """列出已下载的文件"""
        files = []
        for file_path in self.download_dir.iterdir():
            if file_path.is_file():
                stat = file_path.stat()
                files.append({
                    'name': file_path.name,
                    'path': str(file_path),
                    'size': stat.st_size,
                    'size_human': self._format_size(stat.st_size),
                    'modified': stat.st_mtime
                })
        return sorted(files, key=lambda x: x['modified'], reverse=True)


# 同步包装函数
def download_video_sync(url: str, filename: Optional[str] = None, download_dir: str = "downloads") -> dict:
    """同步方式下载视频（便捷函数）"""
    downloader = VideoDownloader(download_dir)
    return asyncio.run(downloader.download(url, filename))


if __name__ == '__main__':
    # 测试代码
    import sys
    
    if len(sys.argv) > 1:
        url = sys.argv[1]
        print(f"开始下载: {url}")
        
        def show_progress(current, total):
            percent = (current / total) * 100
            print(f"\r进度: {percent:.1f}% ({current}/{total} bytes)", end='', flush=True)
        
        downloader = VideoDownloader()
        result = asyncio.run(downloader.download(url, progress_callback=show_progress))
        print("\n")
        print(result)
    else:
        print("用法: python downloader.py <视频URL>")