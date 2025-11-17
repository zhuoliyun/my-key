# 重点研发计划——后端代码

## 数据层面
（1）运行data_utils\数据库访问【新】.py获得帖子的原始数据，存放在data_utils\查询结果\posts\{keyword}.json中

（2）运行data_utils\字段补全.py，将帖子数据进行字段补全，原地补全

（3）运行data_utils\时序.py，生成帖子的时序信息，存放在data_utils\查询结果\time_seq\{keyword}中

（4）根据时序信息，生成指标值：运行data_utils\generate_raw_data.py，存放在data_utils\data_utils\查询结果\raw_data\{keyword}_raw_time_series_data.json中

## 后端层面
运行app.py，启动后端，后端将会运行在http://<local_ip>:5000中

接口调用说明：

调用url：http://localhost:5000/predict

参数：
```json
{
    "keyword": "胖猫",
    "time": "2024-09-08 00:00:00"
}
```

目录结构:
```
├─data_utils
│  ├─data_utils
│  │  └─查询结果  # 需自己新建
│  │      └─raw_data
│  ├─encode
│  │  └─__pycache__
│  ├─查询结果 # 需自己新建
│  │  ├─posts
│  │  ├─raw_data
│  │  ├─time_seq
│  │  │  ├─两会
│  │  │  │  ├─hourly_slices
│  │  │  │  └─simple_timeline
│  │  │  ├─美国大选
│  │  │  │  ├─hourly_slices
│  │  │  │  └─single_time
│  │  │  └─胖猫
│  │  │      ├─hourly_slices
│  │  │      └─single_time
│  │  └─users
│  │      └─两会
│  └─补全
│      └─__pycache__
└─X
    ├─data # 需自己新建
    │  ├─posts
    │  └─users
    │      ├─两会
    │      └─美国大选
    └─methods
        ├─ch1
        │  └─__pycache__
        ├─ch2
        │  └─__pycache__
        ├─ch3
        └─__pycache__
```