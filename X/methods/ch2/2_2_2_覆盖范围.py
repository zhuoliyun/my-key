import json
from datetime import datetime

# 定义中国 34 个省级行政区名称，用于数据过滤
VALID_PROVINCES = {
    "北京市", "天津市", "上海市", "重庆市", "河北省", "山西省", "内蒙古自治区", "辽宁省", "吉林省", "黑龙江省", 
    "江苏省", "浙江省", "安徽省", "福建省", "江西省", "山东省", "河南省", "湖北省", "湖南省", "广东省", 
    "广西壮族自治区", "海南省", "四川省", "贵州省", "云南省", "西藏自治区", "陕西省", "甘肃省", "青海省", "宁夏回族自治区", 
    "新疆维吾尔族自治区", "香港特别行政区", "澳门特别行政区", "台湾省"
}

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

def calculate_geographical_coverage(data, target_time):
    """
    计算地理覆盖度：全球国家比例 + 国内省份比例（仅保留有效的国内省份）
    """
    total_countries = set()
    total_provinces = set()

    for post in data:
        place = post["place"]
            
        # 仅保留在 `VALID_PROVINCES` 里的数据
        if place in VALID_PROVINCES:
            total_provinces.add(place)
        else:
            total_countries.add(place)

    # 假设全球有 224 个国家，中国有 34 个省级行政区
    country_coverage = len(total_countries) / 224 if total_countries else 0
    province_coverage = len(total_provinces) / 34 if total_provinces else 0

    return country_coverage, province_coverage

def normalize_distribution(distribution, total):
    count = len([key for key in distribution.keys() if distribution[key] == 1])
    return count / total if total > 0 else 0

def calculate_population_coverage(data, target_time):
    """
    计算人群覆盖度：年龄、职业、兴趣
    """
    age_distribution = {
        '18岁以下': 0, '18-24岁': 0, '25-34岁': 0, '35-44岁': 0,
        '45-54岁': 0, '55-64岁': 0, '65岁及以上': 0
    }
    job_distribution = {
        "教师": 0, "医生": 0, "销售": 0, "会计师": 0, "律师": 0,
        "行政": 0, "设计师": 0, "工程师": 0, "学生": 0, "其他": 0
    }
    interest_distribution = {
        "时尚": 0, "美妆": 0, "游戏": 0, "运动": 0, "音乐": 0,
        "电影": 0, "美食": 0, "科技": 0, "艺术": 0, "其他": 0,"政治": 0,
    }

    for post in data:
        age = post["age"]
        job = post["work"]
        interest = post["interest"]
        if age:
            if age <= 18:
                age_distribution['18岁以下'] = 1
            elif age > 18 and age <= 24:
                age_distribution['18-24岁'] = 1
            elif age > 24 and age <= 34:
                age_distribution['25-34岁'] = 1
            elif age > 34 and age <= 44:
                age_distribution['35-44岁'] = 1
            elif age > 44 and age <= 54:
                age_distribution['45-54岁'] = 1
            elif age > 54 and age <= 64:
                age_distribution['55-64岁'] = 1
            else:
                age_distribution['65岁及以上'] = 1

        if job and job in job_distribution:
            job_distribution[job] = 1
        if interest and interest in interest_distribution:
            interest_distribution[interest] = 1
    # print(age_distribution, job_distribution, interest_distribution)
    age_coverage = normalize_distribution(age_distribution, len(age_distribution.keys()))
    job_coverage = normalize_distribution(job_distribution, len(job_distribution.keys()))
    interest_coverage = normalize_distribution(interest_distribution, len(interest_distribution.keys()))

    return age_coverage, job_coverage, interest_coverage

def calc_2_2_2(keyword="两会", target_time="2025-03-08 00:00:00", TIME_DIR='桌面/重点研发', weights=None):
    """
    计算 2.2.2 覆盖范围指数
    """
    # 帖子路径
    dt = datetime.strptime(target_time, "%Y-%m-%d %H:%M:%S")
    formatted_time = dt.strftime("%Y-%m-%d-%H")
    file_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keyword}/hourly_slices/{formatted_time}.json"

    data = read_json_file(file_path)

    # 计算地理覆盖度
    country_coverage, province_coverage = calculate_geographical_coverage(data, target_time)

    # 计算人群覆盖度
    age_coverage, job_coverage, interest_coverage = calculate_population_coverage(data, target_time)

    # 平台覆盖度：NULL

    # 设定默认权重
    if weights is None:
        weights = {
            "country_weight": 0.2,
            "province_weight": 0.2,
            "age_weight": 0.2,
            "job_weight": 0.2,
            "interest_weight": 0.2
        }

    # 计算最终覆盖范围指数
    coverage_index = (
        weights["country_weight"] * country_coverage +
        weights["province_weight"] * province_coverage +
        weights["age_weight"] * age_coverage +
        weights["job_weight"] * job_coverage +
        weights["interest_weight"] * interest_coverage
    )

    result = {
        "国家覆盖度": country_coverage,
        "省份覆盖度": province_coverage,
        "年龄覆盖度": age_coverage,
        "职业覆盖度": job_coverage,
        "兴趣覆盖度": interest_coverage,
        "覆盖范围指数": coverage_index
    }

    # print(result)
    return result['覆盖范围指数']

if __name__ == "__main__":
    print(calc_2_2_2())
