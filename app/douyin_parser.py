"""
抖音视频解析器 - 核心功能模块
支持从分享页面提取视频信息，支持高清1080P下载
"""
import re
import json
import requests
import urllib.parse
from typing import Optional, Dict, Any


class DouyinParser:
    """抖音视频解析器"""
    
    def __init__(self):
        self.session = requests.Session()
        self._init_headers()
    
    def _init_headers(self):
        """初始化请求头"""
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Linux; Android 10; SM-G973F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Referer': 'https://www.iesdouyin.com/',
        })
    
    def extract_video_id(self, url: str) -> Optional[str]:
        """从URL中提取视频ID"""
        patterns = [
            r'/video/(\d{19})',
            r'/share/video/(\d{19})',
            r'modal_id=(\d{19})',
            r'item_ids=(\d{19})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        return None
    
    def resolve_short_url(self, short_url: str) -> Optional[str]:
        """解析短链接"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15',
            }
            response = requests.get(short_url, headers=headers, allow_redirects=False, timeout=10)
            if response.status_code in [301, 302, 307, 308]:
                return response.headers.get('Location', '')
            return None
        except Exception as e:
            print(f"解析短链接失败: {e}")
            return None
    
    def parse_from_share_page(self, video_id: str) -> Optional[Dict[str, Any]]:
        """从抖音分享页面解析视频信息"""
        try:
            url = f"https://www.iesdouyin.com/share/video/{video_id}/"
            resp = self.session.get(url, timeout=15)
            
            if resp.status_code != 200:
                print(f"页面请求失败: {resp.status_code}")
                return None
            
            html = resp.text
            
            # 尝试提取RENDER_DATA
            render_pattern = r'<script[^>]*id="RENDER_DATA"[^>]*type="application/json"[^>]*>([^<]*)</script>'
            render_match = re.search(render_pattern, html)
            
            if render_match:
                try:
                    render_data = urllib.parse.unquote(render_match.group(1))
                    data = json.loads(render_data)
                    if 'app' in data and 'videoInfo' in data['app']:
                        return self._format_render_data(data['app']['videoInfo'], video_id)
                except Exception as e:
                    print(f"解析RENDER_DATA失败: {e}")
            
            # 从页面中提取视频信息
            return self._extract_from_html(html, video_id)
            
        except Exception as e:
            print(f"分享页面解析失败: {e}")
            return None
    
    def _extract_from_html(self, html: str, video_id: str) -> Optional[Dict[str, Any]]:
        """从HTML中提取视频信息"""
        try:
            # 提取标题
            title_pattern = r'<meta[^>]*property="og:title"[^>]*content="([^"]*)"'
            title_match = re.search(title_pattern, html)
            title = title_match.group(1) if title_match else '无标题'
            
            # 提取封面
            cover_pattern = r'<meta[^>]*property="og:image"[^>]*content="([^"]*)"'
            cover_match = re.search(cover_pattern, html)
            cover = cover_match.group(1) if cover_match else ''
            
            # 提取视频URL
            video_pattern = r'"video":\s*\{[^}]*"play_addr"[^}]*"url_list":\s*(\[[^\]]*\])'
            video_match = re.search(video_pattern, html)
            
            video_url_wm = ''
            video_url_4k = ''
            video_url_2k = ''
            video_url_hd = ''
            video_url_sd = ''
            
            if video_match:
                try:
                    url_list_str = video_match.group(1).replace('\\u002F', '/')
                    url_list = json.loads(url_list_str)
                    
                    if url_list:
                        video_url_wm = url_list[0]
                        base_url = video_url_wm.replace('/playwm/', '/play/')
                        base_url = re.sub(r'&ratio=[^&]*', '', base_url)
                        # 提供多个清晰度选项
                        video_url_4k = base_url + '&ratio=4k'
                        video_url_2k = base_url + '&ratio=2k'
                        video_url_hd = base_url + '&ratio=1080p'
                        video_url_sd = base_url + '&ratio=720p'
                except Exception as e:
                    print(f"解析视频URL失败: {e}")
            
            # 备用方案
            if not video_url_wm:
                video_id_pattern = rf'(https?://[^"\s]*{video_id}[^"\s]*)'
                video_matches = re.findall(video_id_pattern, html)
                for match in video_matches:
                    if 'play' in match or 'video' in match:
                        video_url_wm = match.replace('\\u002F', '/')
                        base_url = video_url_wm.replace('/playwm/', '/play/')
                        base_url = re.sub(r'&ratio=[^&]*', '', base_url)
                        video_url_4k = base_url + '&ratio=4k'
                        video_url_2k = base_url + '&ratio=2k'
                        video_url_hd = base_url + '&ratio=1080p'
                        video_url_sd = base_url + '&ratio=720p'
                        break
            
            # 提取作者
            author_pattern = r'"nickname":\s*"([^"]*)"'
            author_match = re.search(author_pattern, html)
            author_name = author_match.group(1) if author_match else '未知'
            
            return {
                'success': True,
                'data': {
                    'video_id': video_id,
                    'title': title,
                    'author': {
                        'nickname': author_name,
                        'unique_id': '',
                        'avatar': '',
                    },
                    'video': {
                        'cover': cover,
                        'duration': 0,
                        'width': 0,
                        'height': 0,
                    },
                    'stats': {
                        'digg_count': 0,
                        'comment_count': 0,
                        'share_count': 0,
                        'play_count': 0,
                    },
                    'urls': {
                        'no_watermark_4k': video_url_4k,
                        'no_watermark_2k': video_url_2k,
                        'no_watermark_hd': video_url_hd,
                        'no_watermark': video_url_sd,
                        'with_watermark': video_url_wm,
                        'share_url': f"https://www.douyin.com/video/{video_id}",
                    }
                }
            }
            
        except Exception as e:
            print(f"HTML提取失败: {e}")
            return None
    
    def _format_render_data(self, video_info: dict, video_id: str) -> Dict[str, Any]:
        """格式化RENDER_DATA数据"""
        item = video_info.get('item', {})
        author = item.get('author', {})
        video = item.get('video', {})
        stats = item.get('stats', {})
        
        play_addr = video.get('playAddr', [])
        download_addr = video.get('downloadAddr', [])
        
        video_url_wm = ''
        video_url_hd = ''
        video_url_sd = ''
        
        if play_addr:
            video_url_wm = play_addr[0]
            base_url = video_url_wm.replace('/playwm/', '/play/')
            base_url = re.sub(r'&ratio=[^&]*', '', base_url)
            video_url_hd = base_url + '&ratio=1080p'
            video_url_sd = base_url + '&ratio=720p'
        elif download_addr:
            video_url_wm = download_addr[0]
            base_url = video_url_wm.replace('/playwm/', '/play/')
            base_url = re.sub(r'&ratio=[^&]*', '', base_url)
            video_url_hd = base_url + '&ratio=1080p'
            video_url_sd = base_url + '&ratio=720p'
        
        return {
            'success': True,
            'data': {
                'video_id': video_id,
                'title': item.get('desc', '无标题'),
                'author': {
                    'nickname': author.get('nickname', '未知'),
                    'unique_id': author.get('uniqueId', ''),
                    'avatar': author.get('avatar', [''])[0] if isinstance(author.get('avatar'), list) else '',
                },
                'video': {
                    'cover': video.get('cover', [''])[0] if isinstance(video.get('cover'), list) else '',
                    'duration': video.get('duration', 0),
                    'width': video.get('width', 0),
                    'height': video.get('height', 0),
                },
                'stats': {
                    'digg_count': stats.get('diggCount', 0),
                    'comment_count': stats.get('commentCount', 0),
                    'share_count': stats.get('shareCount', 0),
                    'play_count': stats.get('playCount', 0),
                },
                'urls': {
                    'no_watermark_hd': video_url_hd,
                    'no_watermark': video_url_sd,
                    'with_watermark': video_url_wm,
                    'share_url': f"https://www.douyin.com/video/{video_id}",
                }
            }
        }
    
    def parse_url(self, url: str) -> Optional[Dict[str, Any]]:
        """主解析函数"""
        video_id = self.extract_video_id(url)
        
        if not video_id:
            long_url = self.resolve_short_url(url)
            if long_url:
                video_id = self.extract_video_id(long_url)
        
        if not video_id:
            return {
                'success': False,
                'error': '无法从链接中提取视频ID'
            }
        
        print(f"提取到视频ID: {video_id}")
        
        result = self.parse_from_share_page(video_id)
        
        if result and result.get('success') and result['data']['urls'].get('no_watermark'):
            return result
        
        return {
            'success': False,
            'error': '解析失败，可能是视频已删除或需要登录'
        }


def parse_douyin_url(url: str) -> Optional[Dict[str, Any]]:
    """便捷函数"""
    parser = DouyinParser()
    return parser.parse_url(url)


if __name__ == '__main__':
    test_url = input("请输入抖音分享链接: ")
    result = parse_douyin_url(test_url)
    print(json.dumps(result, ensure_ascii=False, indent=2))