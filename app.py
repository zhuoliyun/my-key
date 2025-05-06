from flask import Flask
import json
from flask import request
from data_utils.encode.encoder import TimeSeriesEncoder
from data_utils.encode.切片 import get_96_hours_data

BASE_DIR='.'

app = Flask(__name__)       # 创建 Flask 应用实例

@app.route('/predict', methods=["POST"])             # 路由：访问根路径
def time_data():
    data = request.json

    keyword = data.get('keyword')       # 获取 GET 参数
    time = data.get('time')

    if not keyword or not time:
        return {"message": "Keyword and time are required.", "code": 400}, 200


    raw_data_path=f"{BASE_DIR}/data_utils/查询结果/raw_data/{keyword}_raw_time_series_data.json"#第一次

    with open(raw_data_path,'r',encoding='utf-8') as f:
        raw_data=json.load(f)

    encoder = TimeSeriesEncoder(keyword)

    raw_data=get_96_hours_data(raw_data, time)  # 左边96小时

    # output_csv = encoder.encode_json_to_csv(raw_data)
    
    # TODO: 预测过程

    return raw_data  # 返回响应内容

if __name__ == '__main__':
    # 直接运行：默认监听 127.0.0.1:5000，自动重载 Debug 模式
    app.run(debug=True, host='0.0.0.0', port=5000)
    # time_data()