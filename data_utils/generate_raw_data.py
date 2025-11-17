import os
import sys
import json
import datetime
from typing import Dict, Any, List
import importlib
from concurrent.futures import ThreadPoolExecutor
from tqdm import tqdm


# 配置路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
BASE_DIR = 'X'
TIME_DIR='.'
METHODS_DIR = os.path.join(BASE_DIR, 'methods')
OUTPUT_DIR = os.path.join(TIME_DIR, 'data_utils/查询结果/raw_data')
# 函数预加载在程序开始时一次性加载所有需要的计算函数避免了在时间循环中重复导入模块的开销
# 配置要加载的函数
TARGET_FUNCTIONS = {
    'ch1': [
        'calc_1_1_1', 'calc_1_1_2','calc_1_1_3','calc_1_1_4','calc_1_1_5','calc_1_1_6','calc_1_1_7',
        'calc_1_2_1','calc_1_2_2',  #,'calc_1_2_3','calc_1_2_4','calc_1_2_5'
        'calc_1_3_1','calc_1_3_2','calc_1_3_3','calc_1_3_4'
    ],
    'ch2': ['calc_2_1_1','calc_2_1_2','calc_2_1_3','calc_2_1_4',
            'calc_2_2_1','calc_2_2_2','calc_2_2_3','calc_2_4_1','calc_2_5_1',
            'calc_2_6_1','calc_2_6_2','calc_2_7_1','calc_2_7_2','calc_2_7_3'],  # 可以取消注释添加ch2的函数
    # 'ch3': []   # 可以取消注释添加ch3的函数
}

def preload_functions() -> Dict[str, Any]:
    """预加载所有计算函数到内存中"""
    function_cache = {}
    
    for chapter, functions in TARGET_FUNCTIONS.items():
        chapter_dir = os.path.join(METHODS_DIR, chapter)
        if not os.path.exists(chapter_dir):
            continue
            
        py_files = sorted([f for f in os.listdir(chapter_dir) if f.endswith('.py') and not f.startswith('_')])
        
        for file in py_files:
            module_name = file[:-3]
            try:
                module = importlib.import_module(f'X.methods.{chapter}.{module_name}')
                for func in functions:
                    if hasattr(module, func):
                        function_cache[f"{chapter}_{module_name}_{func}"] = getattr(module, func)
            except Exception as e:
                print(f"Error importing {module_name} from {chapter}: {e}")
    
    return function_cache

def process_single_timepoint(keywords: str, time_str: str, function_cache: Dict[str, Any]) -> Dict[str, Any]:
    """处理单个时间点的数据"""
    result = {'timestep': time_str}
    
    for func_key, func in function_cache.items():
        try:
            # 特殊处理某些需要不同参数的函数
            if func_key.endswith('calc_3_3_1'):
                result[func_key] = func(keyword=keywords, keywords=None, platforms=["X"], alpha=1.0)
            else:
                result[func_key] = func(keywords, time_str, TIME_DIR)
        except Exception as e:
            print(f"Error calling {func_key} at {time_str}: {e}")
            result[func_key] = None
    
    return result

def process_time_batch(keywords: str, time_batch: List[str], function_cache: Dict[str, Any]) -> List[Dict[str, Any]]:
    """批量处理时间点数据"""
    return [process_single_timepoint(keywords, time_str, function_cache) for time_str in time_batch]

def generate_time_series(
    start_time: datetime.datetime,
    end_time: datetime.datetime,
    delta: datetime.timedelta,
    keywords: str = "美国大选",
    batch_size: int = 100,
    max_workers: int = 4
) -> List[Dict[str, Any]]:
    """生成时间序列数据"""
    # 预加载函数
    function_cache = preload_functions()
    if not function_cache:
        raise ValueError("No functions were loaded successfully")
    
    # 生成所有时间点
    time_points = []
    current_time = start_time
    while current_time <= end_time:
        time_points.append(current_time.strftime('%Y-%m-%d %H:%M:%S'))
        current_time += delta
    
    # 分批并行处理：多线程并行处理
    output_data = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        batches = [
            time_points[i:i + batch_size] 
            for i in range(0, len(time_points), batch_size)
        ]
        
        futures = []
        for batch in batches:
            futures.append(executor.submit(process_time_batch, keywords, batch, function_cache))
        
        for future in tqdm(futures, desc="Processing batches"):
            output_data.extend(future.result())
    
    return output_data

def save_to_json(data: List[Dict[str, Any]], filename: str) -> None:
    """保存数据到JSON文件"""
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
    
    output_path = os.path.join(OUTPUT_DIR, filename)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    
    print(f"Data successfully saved to {output_path}")

if __name__ == '__main__':
    # 配置时间参数
    start_time = datetime.datetime(2025, 1, 1, 0, 0)
    end_time = datetime.datetime(2025, 5, 10, 10, 0)

    delta = datetime.timedelta(minutes=60)
    keywords = "胖猫"
    # 生成数据
    try:
        print("Starting data generation...")
        time_series_data = generate_time_series(
            start_time=start_time,
            end_time=end_time,
            delta=delta,
            batch_size=100,
            max_workers=4
        )
        
        # 保存数据
        save_to_json(time_series_data, f"{keywords}_raw_time_series_data.json")
    except Exception as e:
        print(f"An error occurred during data generation: {e}")
        sys.exit(1)