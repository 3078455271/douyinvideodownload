# 🎬 抖音视频下载器

一个基于 Python + FastAPI 开发的抖音高清无水印视频下载工具。

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ 功能特性

- ✅ 支持抖音短链接解析 (`https://v.douyin.com/xxxxx`)
- ✅ 支持长链接解析 (`https://www.douyin.com/video/xxxxx`)
- ✅ **多清晰度支持：4K / 2K / 1080P / 720P**
- ✅ 高清无水印视频下载
- ✅ 提取视频元数据（标题、作者、封面、播放量等）
- ✅ 异步下载，支持大文件
- ✅ 美观的现代化Web界面
- ✅ 下载历史管理
- ✅ RESTful API接口

## 📸 截图

![界面截图](https://via.placeholder.com/800x450?text=Douyin+Video+Downloader)

## 🚀 快速开始

### 方式一：使用启动脚本（推荐）

**Windows:**
```bash
cd douyin_downloader
start.bat
```

**Linux/Mac:**
```bash
cd douyin_downloader
chmod +x start.sh
./start.sh
```

### 方式二：手动启动

```bash
# 1. 克隆项目
git clone https://github.com/3078455271/douyinvideodownload.git
cd douyinvideodownload

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动服务
python main.py
```

### 方式三：使用 uvicorn

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 访问应用

打开浏览器访问: **http://localhost:8000**

## 📖 使用说明

1. 打开抖音APP，找到想要下载的视频
2. 点击「分享」→「复制链接」
3. 将链接粘贴到网页输入框
4. 点击「解析视频」按钮
5. 选择清晰度（4K / 2K / 1080P / 720P）并下载

## 🎯 支持的链接格式

| 格式 | 示例 |
|------|------|
| 短链接 | `https://v.douyin.com/iPwkM9VJ/` |
| 长链接 | `https://www.douyin.com/video/7619148924456140682` |
| 分享链接 | 从抖音APP复制的任意分享链接 |

## 📦 项目结构

```
douyin_downloader/
├── app/
│   ├── __init__.py          # 包初始化
│   ├── douyin_parser.py     # 抖音视频解析核心模块
│   └── downloader.py        # 异步视频下载器
├── static/
│   └── style.css            # 样式文件
├── templates/
│   └── index.html           # Web界面模板
├── downloads/               # 下载文件存储目录（自动创建）
├── main.py                  # FastAPI主入口
├── requirements.txt         # Python依赖列表
├── start.bat                # Windows启动脚本
├── start.sh                 # Linux/Mac启动脚本
├── README.md                # 项目说明文档
└── LICENSE                  # 开源协议
```

## 🔌 API文档

启动服务后访问: **http://localhost:8000/docs** 查看自动生成的 Swagger API 文档。

### 主要接口

#### 1. 解析视频

```http
POST /api/parse
Content-Type: application/json

{
    "url": "https://v.douyin.com/iPwkM9VJ/"
}
```

**响应示例:**
```json
{
    "success": true,
    "data": {
        "video_id": "7619148924456140682",
        "title": "视频标题",
        "author": {
            "nickname": "作者昵称",
            "unique_id": "author_id",
            "avatar": "头像URL"
        },
        "video": {
            "cover": "封面URL",
            "duration": 15000,
            "width": 1080,
            "height": 1920
        },
        "stats": {
            "digg_count": 10000,
            "comment_count": 500,
            "share_count": 200,
            "play_count": 100000
        },
        "urls": {
            "no_watermark_4k": "4K视频URL",
            "no_watermark_2k": "2K视频URL",
            "no_watermark_hd": "1080P视频URL",
            "no_watermark": "720P视频URL",
            "with_watermark": "带水印视频URL",
            "share_url": "分享链接"
        }
    }
}
```

#### 2. 下载视频

```http
POST /api/download
Content-Type: application/json

{
    "video_url": "https://...",
    "filename": "video_4K.mp4"
}
```

#### 3. 获取文件列表

```http
GET /api/files
```

#### 4. 获取/删除文件

```http
GET /api/file/{filename}
DELETE /api/file/{filename}
```

#### 5. 健康检查

```http
GET /api/health
```

## 🛠️ 技术栈

| 组件 | 技术 |
|------|------|
| 后端框架 | Python 3.8+, FastAPI |
| HTTP客户端 | requests, aiohttp (异步) |
| 模板引擎 | Jinja2 |
| ASGI服务器 | Uvicorn |
| 前端 | HTML5, CSS3, JavaScript (原生) |

## ⚙️ 清晰度说明

| 清晰度 | 说明 |
|--------|------|
| **4K** | 超高清，适用于4K分辨率视频 |
| **2K** | 高清，适用于2K分辨率视频 |
| **1080P** | 全高清，最常用的清晰度 |
| **720P** | 标清，文件较小 |

> **注意**: 实际可下载的最高清晰度取决于视频原始上传质量。如果原始视频是720P，下载4K版本不会有画质提升。

## 📝 开发计划

- [ ] 支持批量下载
- [ ] 支持用户主页视频列表
- [ ] 支持直播回放下载
- [ ] 添加代理支持
- [ ] Docker部署支持
- [ ] 移动端适配优化

## ⚠️ 注意事项

1. 本工具仅供个人学习研究使用
2. 下载他人视频请遵守版权法规
3. 频繁请求可能导致IP被暂时限制
4. 抖音API可能随时更新，如遇问题请提Issue
5. 请勿用于商业用途或侵犯他人权益

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 提交 Pull Request

## 📄 开源协议

本项目采用 [MIT](LICENSE) 协议开源。

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 现代化的Python Web框架
- [aiohttp](https://docs.aiohttp.org/) - 异步HTTP客户端

## 📮 联系方式

- GitHub: [https://github.com/3078455271](https://github.com/3078455271)
- 项目地址: [https://github.com/3078455271/douyinvideodownload](https://github.com/3078455271/douyinvideodownload)

---

⭐ 如果这个项目对你有帮助，请给个 Star 支持一下！