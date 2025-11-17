from collections import defaultdict
import os
import json
from sklearn.preprocessing import MinMaxScaler, StandardScaler, Normalizer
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

def calc_2_1_1(keyword="美国大选",target_time="2025-1-1 00:00:00", TIME_DIR='桌面/重点研发'):
    """
    计算热度指数
    :param keyword: 包含帖文信息的 JSON 文件路径
    :param target_time: 目标时间戳
    :return: 热度指数
    """
    # 帖子路径
    dt = datetime.strptime(target_time, "%Y-%m-%d %H:%M:%S")
    formatted_time = dt.strftime("%Y-%m-%d-%H")
    file_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keyword}/hourly_slices/{formatted_time}.json"
    
    # 初始化计数：提及次数、浏览量
    total_mention_count = 0
    total_viewcount = 0
    total_interaction = 0
    unique_users = set()

    data = read_json_file(file_path)
    
    for post in data:
        # 提及次数计数
        total_mention_count += 1
        user_id = post["user_id_str"]
        # 参与人数计数
        unique_users.add(user_id)
        total_interaction += (
            post["favorite_count"]
            + post["retweet_count"]
            + post["reply_count"]
        )
        total_viewcount += post['viewCount']
    participant_count = len(unique_users)
    PostData = np.array([[total_mention_count, total_viewcount, total_interaction, participant_count]])  # 1样本×4特征
    # 2. Min-Max 归一化到 [0, 1]
    minmax_scaler = MinMaxScaler()
    normalized = minmax_scaler.fit_transform(PostData.T).T  # 转置处理单样本情况
    # print(normalized)
    # 或者用对数归一化，更平衡
    log_data = np.log1p(PostData)  # log(1+x)避免0值
    log_normalized = log_data / np.max(log_data)

    # print(log_normalized)
    # 3. 计算加权热度
    weights = np.array([0.3, 0.2, 0.2, 0.3])  # 假设参与人数和互动量更重要
    heat_index = np.sum(log_normalized * weights)
    # result保存各个参数量，包含："热度指数"、"总浏览量"、"总提及次数"、"总参与人数"、"总互动量"
    result = {
        "热度指数": heat_index,
        "总浏览量": total_viewcount,
        "总提及次数": total_mention_count,
        "总参与人数": participant_count,
        "总互动量": total_interaction
    }
    # print(f"result:{result}")
    return result["热度指数"]
# 按身份分类累加影响力
if __name__=="__main__":
    target_time = "2024-11-20 00:00:00"
    print(calc_2_1_1("美国大选",target_time, TIME_DIR='桌面/重点研发'))

