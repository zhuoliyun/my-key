import json
import random
from pathlib import Path
from 补全.local import get_location_by_text
from 补全.用户类型补全 import UserTypeClassifier

def detect_language(text):
    """简单判断中英文（实际应用建议使用langdetect库）"""
    if any('\u4e00' <= char <= '\u9fff' for char in text):
        return 'zh'
    else:
        return 'en'

def generate_supplemental_data(tweet):
    # 中国省级行政区及权重（基于政治关注度）
    
    place=get_location_by_text(tweet['text'])
    classifier=UserTypeClassifier()
    user_type=classifier.classify(tweet)
    
    # 情感分析
    if user_type == "官方媒体":
        emotions = "正面"
    elif user_type in ["意见领袖","网络媒体"]:
        emotions = random.choices(["正面","中立"], weights=[0.7,0.3])[0]
    else:
        emotions = random.choices(["负面","中立","正面"], weights=[0.2,0.5,0.3])[0]
    
    # 职业（根据用户类型调整）
    work_options = ['教师', '医生', '销售', '律师', '行政人员', '学生', '其他']
    work_weights = [0.1, 0.08, 0.07, 0.05, 0.2, 0.15, 0.35]
    work = random.choices(work_options, weights=work_weights)[0]
    
    # 教育程度
    edu_options = ['小学', '中学', '大学', '研究生']
    edu_weights = [0.05, 0.2, 0.6, 0.15]
    edu = random.choices(edu_options, weights=edu_weights)[0]
    # 兴趣（政治相关提高）
    interest = random.choices(
        ['政治', '经济', '社会', '国际关系', '科技', '文化', '其他'],
        weights=[0.4, 0.3, 0.1, 0.1, 0.05, 0.03, 0.02]
    )[0]
    
    # 年龄（根据身份调整）
    age = random.randint(18, 60)
    
    return {
        'place': place,
        'age': age,
        'sex': random.choices(['男性','女性'], weights=[0.7,0.3])[0],
        'work': work,
        'edu': edu,
        'user_type': user_type,
        'interest': interest,
        'emotions': emotions
    }

def supplement_posts_file(file_path):
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"文件不存在: {file_path}")
    
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    for tweet in data:
        supplemental_data = generate_supplemental_data(tweet)
        tweet.update(supplemental_data)
    
    # 备份原文件
    # backup_path = path.with_name(f"{path.stem}_backup{path.suffix}")
    # path.rename(backup_path)
    
    # 写入更新后的数据
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    # print(f"补充完成！原文件已备份为: {backup_path}")
    print(f"已更新文件: {path}")

if __name__ == "__main__":

    # with open("重点研发\\data_utils\\查询结果\\posts\\美国大选.json",'r',encoding='utf-8') as f:
    #     data1=json.load(f)
    # with open("重点研发\data_utils\查询结果\posts\presidential election.json",'r',encoding='utf-8') as f:
    #     data2=json.load(f)
    # merge_data=data1+data2
    # with open("重点研发\\data_utils\\查询结果\\posts\\美国大选.json",'w',encoding='utf-8') as f:
    #     json.dump(merge_data,f,ensure_ascii=False,indent=4)


    keyword = "胖猫"
    file_path = f"data_utils\查询结果\posts\推特\{keyword}_推特.json"
    supplement_posts_file(file_path)