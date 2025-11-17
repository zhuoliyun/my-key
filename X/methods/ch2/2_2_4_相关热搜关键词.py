
import json
from datetime import datetime
from collections import defaultdict
from sklearn.feature_extraction.text import TfidfVectorizer
import jieba

def extract_hot_keywords(keywords, target_time, TIME_DIR='桌面/重点研发', top_n=5):
    """从文本中自动提取热搜关键词（基于TF-IDF）"""
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 收集所有文本内容
        texts = []
        
        # 检查两个平台数据
        for platform in ['推特']:
            path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"

                
            with open(path, 'r', encoding='utf-8') as f:
                for post in json.load(f):
                    if isinstance(post, dict) and (text := post.get('text')):
                        texts.append(text)
        
        if not texts:
            return []
        
        # 中文分词处理
        jieba.initialize()
        def chinese_tokenizer(text):
            return jieba.lcut(text)
        
        # 计算TF-IDF
        tfidf = TfidfVectorizer(
            tokenizer=chinese_tokenizer,
            stop_words=['的', '了', '是', '在', '和', '就', '都', '而', '及', '与', '这', '那', '你', '我', '他']
        )
        tfidf_matrix = tfidf.fit_transform(texts)
        
        # 获取关键词权重
        feature_names = tfidf.get_feature_names_out()
        word_scores = defaultdict(float)
        for col in tfidf_matrix.nonzero()[1]:
            word = feature_names[col]
            word_scores[word] += tfidf_matrix[0, col]
        
        # 过滤掉事件关键词本身（避免重复）
        main_keywords = set(keywords.split())
        filtered_words = {
            word: score 
            for word, score in word_scores.items() 
            if word not in main_keywords and len(word) > 1  # 去除单字词
        }
        
        # 返回权重最高的top_n个词
        top_keywords = sorted(filtered_words.items(), key=lambda x: x[1], reverse=True)[:top_n]
        return [word for word, score in top_keywords]

    except Exception as e:
        print(f"提取关键词时出错: {e}")
        return []

def calc_2_2_4(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（热搜关键词提取）"""
    return extract_hot_keywords(keywords, target_time, TIME_DIR)

if __name__ == "__main__":
    target_time = "2025-03-08 12:00:00"
    result = calc_2_2_4(target_time=target_time)
    print(f"在时间切片 {target_time} 的热搜关联关键词：")
    for i, keyword in enumerate(result, 1):
        print(f"{i}. {keyword}")