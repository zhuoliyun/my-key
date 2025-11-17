import json
import requests
import os

# API URL (根据实际情况修改 URL)
url = "http://localhost:11434/api/generate"

def qwen(keywords='两会'):
    # 输入数据文件路径
    json_file_path = f'重点研发\\data_utils\\查询结果\\posts\\{keywords}_posts.json'

    # 输出文件夹
    output_dir = f'重点研发\\data_utils\\查询结果\\users\\{keywords}'
    # 读取JSON文件中的数据
    with open(json_file_path, 'r', encoding='utf-8') as file:
        tweet_data = json.load(file)

    # 创建输出文件夹，如果不存在的话
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 模型参数
    model = "qwen2.5:7b"

    # 初始化用户字典，用于避免重复处理
    user_dict = {}

    # 设置每个批次大小
    batch_size = 10
    batch = []

    # 循环遍历推文数据
    for i in range(0, len(tweet_data)):
        # 如果推文的 user_id_str 已经在字典中，则跳过
        if tweet_data[i]["user_id_str"] in user_dict:
            continue

        user_dict[tweet_data[i]["user_id_str"]] = 1

        # 清除不需要的数据字段
        tweet_data[i]['urls'] = ' '
        # tweet_data[i]["text"] = ' '
        tweet_data[i]["a_photo_medias"] = ' '
        tweet_data[i]["a_video_medias"] = ' '
        tweet_data[i]["photo_minio_path"] = ' '
        tweet_data[i]["user_avatar"] = ' '
        # tweet_data[i]["name"] = ' '

        # 将当前推文添加到批次中
        batch.append(tweet_data[i])

        # 当批次大小达到设定的 batch_size 时，发送请求
        if len(batch) >= batch_size:
            print(f"正在处理第 {i + 1} 批数据，共 {len(batch)} 条推文...")

            # 构建请求内容
            content = f"""请严格以JSON格式分析以下推特帖子,不要包含任何Markdown符号或额外解释，不要出现”```json这种格式```"
            {json.dumps(batch, ensure_ascii=False, indent=2)}

            要求：
            1. 返回以下字段信息：user_id_str, place, age, sex, interest, work, edu, emotions, user_type
            2. 所有字段的值只能是字符串形式或者整数形式
            3. 返回的数据严格保持JSON格式
            4. place：中国的省份/除中国外的国家名（中文）,要合理
            5. age:合理的年龄数值，sex:男性/女性。
            6. work:教师/医生/销售/律师/行政人员/学生/其他。
            7. edu:小学/中学/大学/研究生
            8. user_type:普通网民/当事人/官方媒体/网络媒体，普通网民的概率大于96%。
            9. interest:运动/音乐/美食/电影/科技/政治/经济/其他
            10. emotions:负面/中立/正面
            返回的结果必须只是纯JSON格式，不要包含任何Markdown符号或额外解释文本,不要出现”```json这种格式```"！
            我送入10个帖子，每一个帖子都要返回对应的用户信息，即10条用户信息

            """

            # 发送请求
            response = requests.post(url, json={"model": model, "prompt": content, "stream": False})

            # 处理响应
            if response.status_code == 200:
                # 获取并打印结果
                analysis_result = response.json()
                print(f"第 {i + 1} 批数据分析完成，正在保存结果...")

                # 尝试解析返回结果为 JSON 格式
                try:
                    # Ensure that the response is in the desired format
                    result_json = analysis_result['response']

                    # Format the result as JSON before saving
                    if isinstance(result_json, str):
                        result_json = json.loads(result_json)

                    # 手动赋值 user_id_str，确保其与原始推文一致
                    for j in range(len(result_json)):
                        result_json[j]['user_id_str'] = tweet_data[j]["user_id_str"]

                    # Save the formatted result to the file
                    output_file = os.path.join(output_dir, f"batch_{i + 1}.json")
                    with open(output_file, 'w', encoding='utf-8') as f:
                        json.dump(result_json, f, ensure_ascii=False, indent=4)
                    print(f"第 {i + 1} 批数据已保存至：{output_file}")
                except json.JSONDecodeError:
                    print(f"第 {i + 1} 批数据返回内容不是有效的 JSON，已跳过。")
            else:
                print(f"第 {i + 1} 批数据请求失败，状态码：{response.status_code}")

            # 清空批次数据
            batch = []
    print("处理完成，所有批次数据已保存。")



if __name__=="__main__":
    qwen()
