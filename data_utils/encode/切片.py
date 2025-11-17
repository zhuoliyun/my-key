import json
from datetime import datetime, timedelta

def get_left_hours_data(input_json, input_time_str, cnt):
    """
    获取指定时间点之前cnt小时的数据切片
    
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
    start_time = input_time - timedelta(hours=cnt - 1)  # 包含input_time共cnt条
    
    # 4. 筛选符合时间范围的数据
    result = []
    for item in all_data:
        item_time = datetime.strptime(item["timestep"], "%Y-%m-%d %H:%M:%S")
        if start_time <= item_time <= input_time:
            result.append(item)
    
    # 5. 确保结果严格按时间升序排列
    result.sort(key=lambda x: x["timestep"])
    
    # 6. 验证是否正好96条
    if len(result) != cnt:
        print(f"警告：获取到{len(result)}条数据，不是96条。检查原始数据是否完整。")
    
    # 7. 保存结果

    return result

def get_right_hours_data(input_json, input_time_str, cnt):
    """
    获取指定时间点之后47小时的数据切片 (不包括input_time_str)

    参数:
    - input_json: 原始JSON数据列表
    - input_time_str: 输入的时间字符串（格式："YYYY-MM-DD HH:MM:SS"）
    """
    # 1. 加载原始数据
    all_data = input_json

    # 2. 将输入时间转为datetime对象
    input_time = datetime.strptime(input_time_str, "%Y-%m-%d %H:%M:%S")

    # 3. 计算时间范围 (input_time 之后但不包括自身, 到 input_time + 47小时)
    # start_inclusive = input_time # 用于参考，实际不需要这个变量
    end_inclusive = input_time + timedelta(hours=cnt)

    print(f"目标时间范围：从 {input_time} 之后 到 {end_inclusive} (包含)")

    # 4. 筛选符合时间范围的数据
    result = []
    for item in all_data:
        item_time = datetime.strptime(item["timestep"], "%Y-%m-%d %H:%M:%S")
        # 条件：item_time 必须在 input_time 之后 且 小于等于 end_inclusive
        if input_time < item_time <= end_inclusive:
             result.append(item)

    # 5. 确保结果严格按时间升序排列
    result.sort(key=lambda x: x["timestep"])

    # 6. 验证是否正好47条 (如果数据是连续且完整的每小时数据)
    if len(result) != cnt:
        print(f"警告：获取到{len(result)}条数据，期望是47条。检查原始数据或时间范围。")

    # 7. 返回结果
    return result

# 使用示例
if __name__ == "__main__":
    input_json = "your_input_data.json"  # 替换为你的JSON文件路径
    input_time_str = "2024-09-02 00:00:00"   # 你想查询的时间点

    result_before = get_96_hours_data(input_json, input_time_str)
    result_after = get_48_hours_data(input_json, input_time_str)