import json
import argparse
from datetime import datetime

def clean_json_file(input_path: str, output_path: str):

    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 仅保留字典元素
    cleaned_data = [item for item in data if isinstance(item, dict)]
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(cleaned_data, f, ensure_ascii=False, indent=2)


def filter_by_time(input_file: str, output_file: str, cutoff_date: str):
    """
    过滤并删除指定日期前的帖子
    :param input_file: 输入JSON文件路径
    :param output_file: 输出JSON文件路径
    :param cutoff_date: 截止日期(YYYY-MM-DD)
    """
    try:
        # 加载数据并确保是列表
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if not isinstance(data, list):
            raise ValueError("输入文件必须包含JSON数组")

        # 转换截止日期为时间戳
        cutoff_ts = int(datetime.strptime(cutoff_date, "%Y-%m-%d").timestamp())
        
        # 过滤数据
        filtered = [
            tweet for tweet in data 
            if isinstance(tweet, dict) 
            and tweet.get('created_ts', 0) >= cutoff_ts
        ]
        
        # 保存结果
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(filtered, f, ensure_ascii=False, indent=2)
        
        print(f"已删除 {len(data) - len(filtered)} 条早期帖子，保留 {len(filtered)} 条")
        return True

    except Exception as e:
        print(f"处理失败: {str(e)}")
        return False

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', default="重点研发\data_utils\查询结果\posts\presidential election.json", help='输入JSON文件路径')
    parser.add_argument('--date', default="2024-09-01", help='截止日期(YYYY-MM-DD)')
    args = parser.parse_args()

    filter_by_time(args.input, args.input, args.date)

    # input_file = "重点研发\data_utils\查询结果\posts\presidential election.json"

    
    # clean_json_file(input_file, input_file)
    # print(f"非字典元素已过滤，结果保存到 {input_file}")


# import json
# from pathlib import Path
# import os
# def standardize_fields(input_path, output_path):
#     """
#     内存高效处理，统一字段名
#     :param input_path: 输入文件路径
#     :param output_path: 输出文件路径
#     """
#     temp_path = f"{output_path}.tmp"
    
#     with open(input_path, 'r', encoding='utf-8') as fin:
#         data = json.load(fin)
    
#     # 处理数据
#     processed = []
#     for item in data:
#         if not isinstance(item, dict):
#             continue
            
#         # 创建新字典避免修改原数据
#         new_item = item.copy()
#         if 'tweet_id' in new_item and 'id' not in new_item:
#             new_item['id'] = new_item.pop('tweet_id')
#         processed.append(new_item)
    
#     # 写入临时文件
#     with open(temp_path, 'w', encoding='utf-8') as fout:
#         json.dump(processed, fout, ensure_ascii=False, indent=2)
    
#     # 原子操作替换文件
#     Path(temp_path).replace(output_path)
#     print(f"处理完成，结果已保存到 {output_path}")

# # 根据文件大小选择方案
# input_file = "重点研发\data_utils\查询结果\posts\特朗普.json"
# output_file = "重点研发\data_utils\查询结果\posts\特朗普1.json"

# # 对于大于500MB的文件
# if os.path.getsize(input_file) > 500 * 1024 * 1024:
#     print("检测到大文件，使用流式处理...")
#     standardize_fields(input_file, output_file)
# else:
#     print("检测到中小文件，使用内存高效处理...")
#     standardize_fields(input_file, output_file)