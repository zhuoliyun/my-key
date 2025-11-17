import json
from pathlib import Path

def extract_unique_users(posts_file, output_file):
    """
    从帖子数据中提取唯一用户信息，存储为{user_id_str: 用户信息}的字典
    
    :param posts_file: 帖子数据文件路径
    :param output_file: 用户信息输出文件路径
    """
    try:
        # 读取帖子数据
        with open(posts_file, 'r', encoding='utf-8') as f:
            posts = json.load(f)
        
        # 使用字典存储用户信息，键为user_id_str
        users_dict = {}
        
        # 遍历所有帖子，提取用户信息
        for post in posts:
            user_id = post.get('user_id_str', str(post.get('user_id', '')))
            if not user_id or user_id in users_dict:
                continue
            
            # 创建用户字典并存入主字典
            users_dict[user_id] = {
                'place': post.get('place'),
                'age': post.get('age'),
                'sex': post.get('sex'),
                'work': post.get('work'),
                'edu': post.get('edu'),
                'user_type': post.get('user_type'),
                'interest': post.get('interest'),
                # 基础信息
            }
        
        # 确保输出目录存在
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 写入用户数据（整个字典结构）
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(users_dict, f, ensure_ascii=False, indent=2)
        
        print(f"成功提取 {len(users_dict)} 个唯一用户，已保存到 {output_file}")
        
    except Exception as e:
        print(f"处理过程中发生错误: {str(e)}")

if __name__ == "__main__":
    # 配置文件路径
    keywords="美国大选"
    POSTS_FILE = f"重点研发\\data_utils\\查询结果\\posts\\{keywords}.json"
    USERS_FILE = f"重点研发\\X\\data\\users\\{keywords}\\users.json"
    
    # 执行提取
    extract_unique_users(POSTS_FILE, USERS_FILE)