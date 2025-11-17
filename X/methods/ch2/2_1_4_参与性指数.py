import json
from datetime import datetime
import numpy as np
# 读取json文件
def read_json_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
            # print("JSON 文件内容：", data)
            return data
    except FileNotFoundError:
        print(f"错误：文件 '{file_path}' 不存在！")
    except json.JSONDecodeError:
        print(f"错误：文件 '{file_path}' 不是有效的 JSON 格式！")
    except Exception as e:
        print(f"未知错误：{e}")


def calc_2_1_4(keyword="两会",  target_time="2025-02-28 00:00:00", TIME_DIR='桌面/重点研发', keywords=None,weights=None):
    """
    计算并归一化参与性指数
    :param keyword: 当前关键词
    :param keywords: 关键词列表用于计算全局最小最大值
    :param target_time: 目标时间字符串
    :return: 归一化后的参与性指数
    """
    if keywords is None:
        keywords = ["美国大选"]
    # 初始化计数：提及次数、浏览量
    total_favorite_count = 0
    total_reply_count = 0
    total_retweet_count = 0
    total_viewcount = 0
    if weights is None:
        weights = {
            '点赞数': 0.25,
            '浏览量': 0.25,
            '转发数': 0.25,
            '回复数': 0.25
        }
    # 帖子路径
    dt = datetime.strptime(target_time, "%Y-%m-%d %H:%M:%S")
    formatted_time = dt.strftime("%Y-%m-%d-%H")
    file_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keyword}/hourly_slices/{formatted_time}.json"
    data = read_json_file(file_path)

    for post in data:
        total_favorite_count += post["favorite_count"]
        total_reply_count += post["reply_count"]
        total_retweet_count += post["retweet_count"]
        total_viewcount += post["viewCount"]
    PostData = np.array([[total_favorite_count, total_reply_count, total_retweet_count, total_viewcount]])  # 1样本×4特征
    # 或者用对数归一化，更平衡
    log_data = np.log1p(PostData)  # log(1+x)避免0值
    log_normalized = log_data / np.max(log_data)

    # 3. 计算加权热度
    weights = np.array([0.3, 0.2, 0.2, 0.3])  # 假设参与人数和互动量更重要
    engagement_index = np.sum(log_normalized * weights)
    result = {
        "参与性指数": engagement_index,
        "总浏览量": total_viewcount,
        "总点赞量": total_favorite_count,
        "总评论量": total_reply_count,
        "总转发量": total_retweet_count
    }
    return result["参与性指数"]

if __name__ == "__main__":
    print("参与性指数为：", calc_2_1_4())
