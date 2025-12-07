# train_cnn_face.py
import os
import cv2
import numpy as np
from cnn_model import train, SIZE

# 1. 从 TrainingImage 读取图片和标签
data_dir = "TrainingImage"

images = []
labels = []  # 整数标签
id_list = []  # 存所有出现过的 ID 或 Name，用来做映射

for fname in os.listdir(data_dir):
    if not fname.lower().endswith(".jpg"):
        continue
    path = os.path.join(data_dir, fname)
    # 你的命名规则：name.serial.Id.sampleNum.jpg
    parts = fname.split(".")
    # 举例：["张三","1","2023001","1","jpg"]
    if len(parts) < 5:
        continue
    name = parts[0]
    stu_id = parts[2]  # 你可以选 name 或 stu_id 做分类标签

    if stu_id not in id_list:
        id_list.append(stu_id)
    label_idx = id_list.index(stu_id)  # 0,1,2,...

    img = cv2.imread(path)
    img = cv2.resize(img, (SIZE, SIZE))
    img = img.astype(np.float32) / 255.0

    images.append(img)
    labels.append(label_idx)

images = np.array(images)  # [N,64,64,3]
labels = np.array(labels)  # [N]

# 2. 转成 one-hot
classnum = len(id_list)
labels_onehot = np.zeros((len(labels), classnum), dtype=np.float32)
for i, idx in enumerate(labels):
    labels_onehot[i, idx] = 1.0

# 3. 调用你的 CNN 训练
tfsavepath = "./model/cnn_face.ckpt"
os.makedirs("./model", exist_ok=True)
train(images, labels_onehot, tfsavepath)

# 4. 把 id_list 存下来，方便预测时映射回学号
import json

with open("./model/id_map.json", "w", encoding="utf-8") as f:
    json.dump(id_list, f, ensure_ascii=False)
print("id_list:", id_list)
