import json
from datetime import datetime, timedelta

def get_96_hours_data(input_json, input_time_str):
    """
    获取指定时间点之前96小时的数据切片
    
    参数:
    - input_json_path: 原始JSON文件路径
    - input_time_str: 输入的时间字符串（格式："YYYY-MM-DD HH:MM:SS"）
    - output_json_path: 输出的JSON文件路径
    """
    # 1. 加载原始数据
    
    all_data = input_json
    
    # 2. 将输入时间转为datetime对象
    input_time = datetime.strptime(input_time_str, "%Y-%m-%d %H:%M:%S")
    
    # 3. 计算时间范围（input_time之前的96小时）
    start_time = input_time - timedelta(hours=95)  # 包含input_time共96条
    
    # 4. 筛选符合时间范围的数据
    result = []
    for item in all_data:
        item_time = datetime.strptime(item["timestep"], "%Y-%m-%d %H:%M:%S")
        if start_time <= item_time <= input_time:
            result.append(item)
    
    # 5. 确保结果严格按时间升序排列
    result.sort(key=lambda x: x["timestep"])
    
    # 6. 验证是否正好96条
    if len(result) != 96:
        print(f"警告：获取到{len(result)}条数据，不是96条。检查原始数据是否完整。")
    
    # 7. 保存结果

    return result

# 使用示例
if __name__ == "__main__":
    input_json = "your_input_data.json"  # 替换为你的JSON文件路径
    input_time_str = "2024-09-02 00:00:00"   # 你想查询的时间点
    
    result=get_96_hours_data(input_json, input_time_str)