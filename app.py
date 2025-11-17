from flask import Flask
import json
from flask import request
from flask_cors import CORS
from data_utils.encode.encoder import TimeSeriesEncoder
from data_utils.encode.切片 import get_left_hours_data, get_right_hours_data

BASE_DIR='.'

app = Flask(__name__)       # 创建 Flask 应用实例
CORS(app) # 全局允许跨域请求

@app.route('/predict_back/calc', methods=["POST"])             # 路由：访问根路径
def time_data():
    data = request.json

    keyword = data.get('keyword')       # 获取 GET 参数
    time = data.get('time')
    left_cnt = int(data.get("left_cnt"))
    right_cnt = int(data.get("right_cnt"))
    
    if not keyword or not time or not left_cnt or not right_cnt:
        return {"message": "Keyword and time are required.", "code": 400}, 200


    raw_data_path=f"{BASE_DIR}/data_utils/查询结果/raw_data/{keyword}_raw_time_series_data.json"#第一次

    with open(raw_data_path,'r',encoding='utf-8') as f:
        raw_data=json.load(f)

    # encoder = TimeSeriesEncoder(keyword)

    left_data = get_left_hours_data(raw_data, time, left_cnt)  # 左边96小时

    right_data = get_right_hours_data(raw_data, time, right_cnt) # 右边48小时
    # output_csv = encoder.encode_json_to_csv(raw_data)
    
    print(len(left_data),len(right_data))
    all_data = left_data + right_data


    return all_data  # 返回响应内容

if __name__ == '__main__':
    # 直接运行：默认监听 127.0.0.1:5000，自动重载 Debug 模式
    app.run(debug=False, host='0.0.0.0', port=5000)
    # time_data()