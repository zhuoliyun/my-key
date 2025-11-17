import re
from typing import Dict, Any, Optional

class UserTypeClassifier:
    def __init__(self):
        # 预编译正则表达式（提升效率）
        self.trump_pattern = re.compile(r'(realdonaldtrump|teamtrump|donaldjtrumpjr)')
        self.media_pattern = re.compile(r'(news|media|press|报道|新闻|网)')
        self.official_pattern = re.compile(r'(cctv|xinhua|peopledaily|bbc|cnn|政府|gov)')

    def classify(self, tweet: Dict[str, Any]) -> str:
        """
        核心分类方法
        :param tweet: 原始推文字典
        :return: 用户类型字符串
        """
        # 安全获取字段（带默认值）
        if tweet['user_screen_name']!=None:
            user = tweet.get('user_screen_name', '').lower() or ''  # 处理None和空字符串
        else:
            user = None
            
        desc = tweet.get('user_description', '').lower()
        name = tweet.get('name', '').lower()
        verified = tweet.get('verified', False)
        followers = tweet.get('followers_count', 0)
        retweets = tweet.get('retweet_count', 0)
        urls = tweet.get('a_urls', [])
        text = tweet.get('text', '').lower()

        # ===== 判定逻辑 =====
        if self._is_party_involved(user, name, desc, followers):
            return '当事人'
        elif self._is_official_media(user, desc, verified):
            return '官方媒体'
        elif self._is_network_media(desc, urls, text):
            return '网络媒体'
        elif self._is_opinion_leader(followers, retweets, verified, desc):
            return '意见领袖'
        else:
            return '普通网民'

    def _is_party_involved(self, user: str, name: str, desc: str, followers: int) -> bool:
        """当事人判定（三层验证）"""
        # 处理空用户名
        if not user:
            return False
        
        # 1. 精确匹配
        if self.trump_pattern.fullmatch(user):
            return True
        
        # 2. 关键词组合
        trump_keywords = {'trump', 'donald'}
        name_keywords = {'donald trump', 'president trump'}
        
        # 3. 排除条件
        return (
            (any(kw in user for kw in trump_keywords) or 
            any(kw in name for kw in name_keywords)
        ) and (
            not self.media_pattern.search(user) and 
            followers > 1000
        ))

    def _is_official_media(self, user: str, desc: str, verified: bool) -> bool:
        """官方媒体判定"""
        return (
            verified and 
            (self.official_pattern.search(user) or 
             '官方' in desc)
        )

    def _is_network_media(self, desc: str, urls: list, text: str) -> bool:
        """网络媒体判定"""
        media_keywords = {'news', '报道', 'breaking', 'update'}
        return (
            (any(kw in text for kw in media_keywords)) and 
            '个人' not in desc
        )

    def _is_opinion_leader(self, followers: int, retweets: int, verified: bool, desc: str) -> bool:
        """意见领袖判定"""
        leader_keywords = {'专家', '教授', 'author', 'ceo'}
        return (
            followers > 10000 or 
            retweets > 5000 or 
            (verified and followers > 5000) or
            any(kw in desc for kw in leader_keywords)
        )


# 测试用例
if __name__ == '__main__':
    classifier = UserTypeClassifier()
    
    test_cases = [
        {"user_screen_name": None, "text": "测试空用户名"},  # 应返回普通网民
        {"user_screen_name": "", "verified": True},  # 应返回普通网民
        {"user_screen_name": "realDonaldTrump"},  # 应返回当事人
        {"user_screen_name": "CNN", "verified": True},  # 应返回官方媒体
        {"user_screen_name": "news_network", "a_urls": ["url1", "url2"]},  # 应返回网络媒体
        {"user_screen_name": "prof_smith", "followers_count": 20000}  # 应返回意见领袖
    ]
    
    for tweet in test_cases:
        print(f"输入: {tweet.get('user_screen_name')} -> 分类: {classifier.classify(tweet)}")