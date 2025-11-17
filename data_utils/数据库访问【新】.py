
from elasticsearch import Elasticsearch, exceptions
import json
import hashlib
import time
import os
from tenacity import retry, stop_after_attempt, wait_exponential
import glob
from datetime import datetime,timedelta

def generate_time_slices(start_time, end_time, interval_hours=1):
    """生成时间切片"""
    current_time = start_time
    while current_time < end_time:
        next_time = current_time + timedelta(hours=interval_hours)
        yield current_time, next_time
        current_time = next_time

def sanitize_filename(filename):
    """替换文件名中的非法字符"""
    illegal_chars = '\\/:*?"<>|'
    for char in illegal_chars:
        filename = filename.replace(char, '_')
    return filename
# 将日期字符串转换为 Unix 时间戳（毫秒）
def date_to_timestamp(date_str):
    dt = datetime.strptime(date_str, "%Y-%m-%dT%H:%M:%SZ")
    return int(dt.timestamp() * 1000)  # 转换为毫秒

def delete_scroll_files():
    """删除滚动 ID 文件"""
    current_directory = os.getcwd()
    files_to_delete = glob.glob(os.path.join(current_directory, "scroll*"))
    for file in files_to_delete:
        try:
            os.remove(file)
            print(f"Deleted: {file}")
        except Exception as e:
            print(f"Error deleting {file}: {e}")

class ES:
    def __init__(self):
        """初始化 Elasticsearch 客户端"""
        self.es = Elasticsearch(
            ["http://202.127.28.204:14920"],
            basic_auth=("researcher", "researcher_readonly_password!"),
            request_timeout=60  # 增加请求超时时间
        )

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def clear_scroll_with_retry(self, scroll_id):
        """清理滚动上下文（带重试机制）"""
        try:
            self.es.options(ignore_status=[404]).clear_scroll(body={'scroll_id': [scroll_id]})
            print("滚动上下文已清理")
        except Exception as e:
            print(f"清理滚动上下文失败：{e}")
            raise e

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def scan(self, query, index, scroll='30m', window=10000, size=0, offset=0, fields=None, routing=None,
            clear_scroll=True, sort=None, sleep=0, file_save=False, query_task_id=None, **scroll_kwargs):
        """执行滚动查询，返回数据生成器"""
        query_str = json.dumps(query)
        scroll_id = None
        scroll_total = 0

        try:
            # 如果查询结果数量小于等于 10000，直接使用普通查询
            if size and size + offset <= 10000:
                query["size"] = size
                query["from"] = offset
                if sort:
                    query["sort"] = sort

                resp = self.es.search(
                    body=query,
                    index=index,
                    _source_includes=fields,
                    routing=routing
                )
                for hit in resp['hits']['hits']:
                    yield hit
                return

            # 初始化滚动查询
            if not scroll_id:
                query["size"] = window
                if sort:
                    query["sort"] = sort

                resp = self.es.search(
                    body=query,
                    index=index,
                    scroll=scroll,
                    _source_includes=fields,
                    routing=routing
                )
                scroll_id = resp.get('_scroll_id')
                scroll_total = resp.get('hits', {}).get('total', {}).get('value', 0)

                if file_save:
                    self._save_scroll_id(query_task_id, query_str, scroll_id, scroll_total)

            # 处理初始查询结果
            for hit in resp['hits']['hits']:
                yield hit

            # 继续滚动查询
            while True:
                time.sleep(sleep)
                resp = self.es.scroll(scroll_id=scroll_id, scroll=scroll, **scroll_kwargs)
                scroll_id = resp.get('_scroll_id')

                if not resp['hits']['hits']:
                    break

                # 处理当前批次的文档
                for hit in resp['hits']['hits']:
                    yield hit

        except exceptions.NotFoundError:
            print("滚动上下文失效，重新初始化查询")
            resp = self.es.search(
                body=query,
                index=index,
                scroll=scroll,
                _source_includes=fields,
                routing=routing
            )
            scroll_id = resp.get('_scroll_id')
            scroll_total = resp.get('hits', {}).get('total', {}).get('value', 0)

            # 处理初始查询结果
            for hit in resp['hits']['hits']:
                yield hit

        except Exception as e:
            print(f"查询失败：{e}")
            raise e  # 重新抛出异常

        finally:
            # 确保滚动上下文被清理
            if scroll_id and clear_scroll:
                try:
                    self.clear_scroll_with_retry(scroll_id)
                except Exception as e:
                    print(f"清理滚动上下文失败：{e}")
            
    def _save_scroll_id(self, query_task_id, query_str, scroll_id, scroll_total):
        """保存滚动 ID 到文件"""
        m = hashlib.md5()
        m.update(query_str.encode())
        file_path = f'scroll_ids_{query_task_id}_{m.hexdigest()}.json'

        with open(file_path, 'w') as s_id_file:
            json.dump({
                'scroll_id': scroll_id,
                'query_body': query_str,
                'scroll_total': scroll_total,
            }, s_id_file)

    def get_all_data(self, index, search):
        """获取所有数据"""
        print("开始查询")
        return self.scan(
            index=index,
            query=search,
            size=0,
            window=1000,
            file_save=True
        )
    
if __name__=="__main__":

    
    es_client = ES()
    mode = 1 # 运行模式[0, 1, 2, 3]，具体见下面注释
    keywords = "胖猫" # 关键词
    if mode == 0:
        # 调用函数删除文件
        delete_scroll_files()

        
        ## 根据按照关键词采集任务进行数据搜索
        
        search = {
            "search" : {
                "query": {
                    "bool": {
                        "must": [{
                                "term": {
                                    "query": keywords
                                }
                            }
                        ]
                    }
                }
            },
            "index_name" : "new-tweets-*"
        }
        task=search
        data_generator = es_client.get_all_data(index=task['index_name'], search=task["search"])
    elif mode == 1:
        delete_scroll_files()

        ## 根据采集的结果数据text中的内容匹配

        search = {
            "search" : {
                "query": {
                    "match": {
                        "text": keywords
                    }
                }
            },
            "index_name" : "2025-**-tweets-part-0*"
        }
        task=search
        data_generator = es_client.get_all_data(index=task['index_name'], search=task["search"])
    elif mode == 2:
        pass
    elif mode == 3:
        # 调用函数删除文件
        delete_scroll_files()

        # 用户信息查询
        user_id = 659333
        search = {
            "search": {
                "query": {
                    "match": {
                        "user_id": user_id  # 指定要查询的用户 ID
                    }
                }
            },
            "index_name": "hl-tw-users"
        }
        task=search
        data_generator = es_client.get_all_data(index=task['index_name'], search=task["search"])


    if mode == 0:
        save_path = os.path.join('data_utils\\查询结果', 'posts', f"{keywords}.json")

        for hit in data_generator:
            if "query" in hit["_source"]:
                print(hit["_source"]['text'])

            with open(save_path, "a", encoding='utf-8') as f:
                json.dump(hit["_source"], f, ensure_ascii=False, indent=4)
                f.write(",\n")

    elif mode == 1:
        save_path = os.path.join('data_utils\\查询结果', 'posts', f"{keywords}.json")
        for hit in data_generator:
            if "query" in hit["_source"]:
                print(hit["_source"]['text'])

            with open(save_path, "a", encoding='utf-8') as f:
                json.dump(hit["_source"], f, ensure_ascii=False, indent=4)
                f.write(",\n")
    elif mode == 2:
    # 调用函数删除文件
        delete_scroll_files()

        # 初始化 Elasticsearch 客户端

        # 加载帖子数据
        with open("data_utils\\查询结果\\posts\\两会_posts.json", 'r', encoding='utf-8') as f:
            posts = json.load(f)

        # 遍历每个帖子
        for post in posts:
            post_id = post["user_id_str"]
            print(f"正在查询帖子 ID: {post_id}")

            # 构建查询条件
            search = {
                "query": {
                    "match": {
                        "id": post_id  # 确保字段名正确
                    }
                }
            }
            task = {"index_name": "tweet_timing_sequence", "search": search}

            try:
                # 执行查询
                data_generator = es_client.get_all_data(index=task['index_name'], search=task["search"])

                # 设置保存路径
                save_dir = os.path.join('data_utils\\查询结果', 'time_sequences_by_id')
                os.makedirs(save_dir, exist_ok=True)  # 确保保存目录存在
                save_path = os.path.join(save_dir, f"{post_id}_time_sequences.json")

                # 写入文件
                with open(save_path, "a", encoding='utf-8') as f:
                    f.write("[\n")  # 开始写入 JSON 数组
                    first_entry = True
                    for hit in data_generator:
                        print("查询到一条结果")

                        # 如果不是第一条数据，先写入逗号
                        if not first_entry:
                            f.write(",\n")
                        else:
                            first_entry = False

                        # 写入数据
                        json.dump(hit["_source"], f, ensure_ascii=False, indent=4)
                    f.write("\n]")  # 结束 JSON 数组

            except Exception as e:
                print(f"查询或写入文件失败：{e}")
    elif mode == 3:
        save_path = os.path.join('data_utils\\查询结果', 'users', f"{user_id}.json")
        for hit in data_generator:
            print("查询到一条结果")
            if "query" in hit["_source"]:
                print(hit["_source"]['text'])

            with open(save_path, "a", encoding='utf-8') as f:
                json.dump(hit["_source"], f, ensure_ascii=False, indent=4)
    elif mode == 4:
        pass
 
      
