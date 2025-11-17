import json
import random
from datetime import datetime, timedelta
import os
import math
from collections import defaultdict

class RobustTimelineGenerator:
    def __init__(self):
        self.single_dir = "data_utils/查询结果/time_seq/胖猫/single_time"
        self.hourly_dir = "data_utils/查询结果/time_seq/胖猫/hourly_slices"
        os.makedirs(self.single_dir, exist_ok=True)
        os.makedirs(self.hourly_dir, exist_ok=True)
        
        # 更安全的指标配置
        self.metric_config = {
            'favorite_count': {'default': 1, 'growth': 1.15, 'decay': 0.88, 'type': int},
            'retweet_count': {'default': 1, 'growth': 1.3, 'decay': 0.8, 'type': int},
            'reply_count': {'default': 1, 'growth': 1.1, 'decay': 0.9, 'type': int},
            'viewCount': {'default': 10, 'growth': 1.2, 'decay': 0.75, 'type': int}
        }

    def _clean_post(self, post):
        """数据清洗：确保字段类型正确"""
        cleaned = post.copy()
        
        # 强制转换ID字段为字符串
        for id_field in ['id', 'id', 'tweet_id', 'user_id_str']:
            if id_field in cleaned:
                cleaned[id_field] = str(cleaned[id_field])
        
        # 处理时间戳
        if 'created_ts' in cleaned:
            try:
                cleaned['created_ts'] = int(float(cleaned['created_ts']))
            except (ValueError, TypeError):
                cleaned['created_ts'] = int(datetime.now().timestamp())
        
        # 清理指标字段
        for metric in self.metric_config:
            if metric in cleaned:
                try:
                    cleaned[metric] = self.metric_config[metric]['type'](float(cleaned[metric]))
                except (ValueError, TypeError):
                    cleaned[metric] = self.metric_config[metric]['default']
        
        return cleaned

    def _safe_get_metric(self, post, metric):
        """安全获取指标值"""
        value = post.get(metric)
        config = self.metric_config[metric]
        
        try:
            return config['type'](float(value)) if value not in [None, ''] else config['default']
        except (ValueError, TypeError):
            return config['default']

    def _calc_lifetime(self, post):
        """计算生命周期（带类型检查）"""
        try:
            fav = self._safe_get_metric(post, 'favorite_count')
            ret = self._safe_get_metric(post, 'retweet_count')
            engagement = fav + ret * 2
            return min(72, max(6, int(math.log(engagement + 10) * 10)))
        except:
            return 12  # 默认生命周期

    def _generate_metrics(self, post, hour_offset, lifetime):
        """生成带类型安全的指标"""
        progress = min(1.0, hour_offset / lifetime)
        
        # 热度曲线
        curve = math.sin(progress * math.pi) if progress < 0.5 else math.cos((progress - 0.5) * math.pi)
        
        metrics = {}
        for metric, config in self.metric_config.items():
            base_value = self._safe_get_metric(post, metric)
            
            try:
                if progress < 0.4:
                    value = base_value * (config['growth'] ** hour_offset)
                else:
                    peak = base_value * (config['growth'] ** (0.4 * lifetime))
                    value = peak * (config['decay'] ** (hour_offset - 0.4 * lifetime))
                
                value *= (0.5 + 0.5 * curve) * (0.9 + 0.2 * random.random())
                metrics[metric] = config['type'](max(1, value))
            except:
                metrics[metric] = config['default']
        
        return metrics

    def process_post(self, post):
        """处理单个帖子（带异常捕获）"""
        try:
            post = self._clean_post(post)
            
            if not all(k in post for k in ['id', 'created_ts', 'user_id_str', 'text']):
                return None
                
            created_dt = datetime.fromtimestamp(post['created_ts'])
            lifetime = self._calc_lifetime(post)
            
            timeline = {
                'id': post['id'],
                'user_id_str': post['user_id_str'],
                'created_hour': created_dt.isoformat() + 'Z',
                'text': post['text'],
                'metrics': []
            }
            
            # 添加可选元数据
            for field in ['place', 'age', 'sex', 'work', 'edu', 'user_type', 'interest', 'emotions']:
                if field in post:
                    timeline[field] = post[field]
            
            # 生成每小时数据
            for hour in range(lifetime + 1):
                current_time = created_dt + timedelta(hours=hour)
                metrics = self._generate_metrics(post, hour, lifetime)
                
                timeline['metrics'].append({
                    'hour_offset': hour,
                    'timestamp': current_time.isoformat() + 'Z',
                    **metrics
                })
            
            return timeline
        except Exception as e:
            print(f"处理帖子 {post.get('id')} 时遇到错误（已使用默认值处理）: {str(e)}")
            return self._create_fallback_timeline(post)

    def _create_fallback_timeline(self, post):
        """创建降级时间线（当主要处理失败时）"""
        try:
            created_dt = datetime.fromtimestamp(int(post.get('created_ts', datetime.now().timestamp())))
            return {
                'id': str(post.get('id', 'unknown')),
                'user_id_str': str(post.get('user_id_str', 'unknown')),
                'created_hour': created_dt.isoformat() + 'Z',
                'text': post.get('text', ''),
                'metrics': [{
                    'hour_offset': 0,
                    'timestamp': created_dt.isoformat() + 'Z',
                    **{metric: config['default'] for metric, config in self.metric_config.items()}
                }]
            }
        except:
            return None

    def process_file(self, input_file):
        """处理输入文件"""
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                posts = data if isinstance(data, list) else [data]
        except Exception as e:
            print(f"文件加载失败: {str(e)}")
            return

        hourly_slices = defaultdict(list)
        success = failed = 0

        for post in posts:
            timeline = self.process_post(post)
            if not timeline:
                failed += 1
                continue
                
            # 保存单个帖子文件
            try:
                with open(f"{self.single_dir}/post_{timeline['id']}.json", 'w', encoding='utf-8') as f:
                    json.dump(timeline, f, ensure_ascii=False, indent=2)
            except:
                failed += 1
                continue
                
            # 添加到小时切片
            for metric in timeline['metrics']:
                hour_key = metric['timestamp'][:13].replace('T', '-')
                hourly_slices[hour_key].append({
                    **{k: timeline[k] for k in [
                        'id', 'user_id_str', 'created_hour', 'text',
                        'place', 'age', 'sex', 'work', 'edu', 'user_type',
                        'interest', 'emotions'
                    ] if k in timeline},
                    **metric
                })
            
            success += 1
        
        # 保存小时切片
        for hour_key, posts_in_hour in hourly_slices.items():
            try:
                with open(f"{self.hourly_dir}/{hour_key}.json", 'w', encoding='utf-8') as f:
                    json.dump(posts_in_hour, f, ensure_ascii=False, indent=2)
            except:
                print(f"无法保存小时切片: {hour_key}")
        
        print(f"处理结果: 成功 {success} 条 | 失败 {failed} 条")
        if failed > 0:
            print("注：部分帖子因数据问题使用默认值处理")

# 使用示例
if __name__ == '__main__':
    processor = RobustTimelineGenerator()
    keyword = "胖猫"
    input_path = f"data_utils\查询结果\posts\推特\{keyword}_推特.json"

    if os.path.exists(input_path):
        processor.process_file(input_path)
    else:
        print(f"输入文件不存在: {input_path}")