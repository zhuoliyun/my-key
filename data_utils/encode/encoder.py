import json
import os
import csv
import torch
import torch.nn as nn

class TimeSeriesEncoder:
    def __init__(self, keyword):
        # 初始化必要的路径和模型
        self.users_index_path = f"./X/data/users/{keyword}/users.json"
        self.keywords_index_path = f"./X/data/users/{keyword}/all_keywords_freq.json"
        self.embedding_dim = 50
        
    def dict_encoded(self, dict_data):
        return list(dict_data.values())

    def value_encoded(self, value):
        return [round(value, 4)]

    def get_data_index(self, file_path):
        """从JSON文件中提取所有键"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return list(data.keys())

    def topk_embedding(self, top_k, data_info):
        """对top_k数据进行嵌入编码"""
        # 创建线性层
        linear_layer = nn.Linear(len(data_info), self.embedding_dim)
        
        # 创建独热编码
        encoded_list = [0] * len(data_info)
        for i, item_id in enumerate(data_info):
            if item_id in top_k:
                encoded_list[i] = 1
                
        # 获取嵌入表示
        ids_tensor = torch.tensor(encoded_list, dtype=torch.float)
        encoded_list = linear_layer(ids_tensor).tolist()
        return [round(x, 4) for x in encoded_list]

    def encode_element(self, key, value):
        """根据键值类型选择合适的编码方式"""
        if key == 'timestep':
            return value
        elif key == '2_2_4_Related_hot_search_keywords':
            data_info = self.get_data_index(self.keywords_index_path)
            return self.topk_embedding(value, data_info)
        else:
            if isinstance(value, dict):
                return self.dict_encoded(value)
            elif isinstance(value, (int, float)):
                return self.value_encoded(value)
            elif isinstance(value, list):
                data_info = self.get_data_index(self.users_index_path)
                return self.topk_embedding(value, data_info)
            return []

    def encode_json_to_csv(self, raw_data, output_csv_path="桌面/重点研发/data_utils/查询结果/raw_data"):
        """
        主函数：将JSON文件编码为CSV
        
        参数:
        - input_json_path: 输入JSON文件路径
        - output_csv_path: 输出CSV文件路径(可选)
        
        返回:
        - 编码后的CSV文件路径
        """
        try:
            # 读取输入文件
                
            # 编码数据
            encoded_data = []
            for entry in raw_data:
                encoded_vector = []
                for key, value in entry.items():
                    if key == 'timestep':
                        encoded_vector.append(self.encode_element(key, value))
                    else:
                        encoded_vector.extend(self.encode_element(key, value))
                encoded_data.append(encoded_vector)
            
            # 确定输出路径
            
            output_csv_path = os.path.join(output_csv_path, "encoded_time_series.csv")
            
            # 写入CSV文件
            with open(output_csv_path, 'w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f)
                # 写入表头
                header = ["date"] + [str(i) for i in range(len(encoded_data[0])-1)]
                writer.writerow(header)
                # 写入数据
                writer.writerows(encoded_data)
                
            print(f"数据已成功编码并保存到: {output_csv_path}")
            return output_csv_path
            
        except Exception as e:
            print(f"编码过程中发生错误: {e}")
            return None

# 使用示例
if __name__ == "__main__":
    encoder = TimeSeriesEncoder()
    input_json = "/home/weihao/develop_project/重点研发新/X/data/raw_time_series_data.json"
    output_csv = encoder.encode_json_to_csv(input_json)