############################################# IMPORTING ################################################
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox as mess
import tkinter.simpledialog as tsd
import cv2, os
import csv
import numpy as np
from PIL import Image
import pandas as pd
import datetime
import time
import os
import csv
import dlib
import face_recognition
import json
import numpy as np
from cnn_model import validate, SIZE

MODEL_PATH = "./model/cnn_face.ckpt"
ID_MAP_PATH = "./model/id_map.json"

if os.path.exists(ID_MAP_PATH):
    with open(ID_MAP_PATH, "r", encoding="utf-8") as f:
        ID_LIST = json.load(f)  # ["26455", "1561", ...]
    CLASS_NUM = len(ID_LIST)
else:
    ID_LIST = []
    CLASS_NUM = 0


# 清空数据文件和图像文件夹，重置系统的状态
def reset_data():
    # 清空StudentDetails.csv
    with open("StudentDetails/StudentDetails.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["SERIAL NO.", "", "ID", "", "NAME"])  # 重新写入表头

    # 清空TrainingImage文件夹中的所有图片
    folder_path = "TrainingImage"
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        try:
            if os.path.isfile(file_path):
                os.unlink(file_path)  # 删除文件
            else:
                os.rmdir(file_path)  # 删除空文件夹
        except Exception as e:
            print(f"Failed to delete {file_path}. Reason: {e}")

    # 输出清空数据的提示
    print("Data reset successfully. You can now start fresh.")


# 自动创建指定路径的文件夹
def assure_path_exists(path):
    dir = os.path.dirname(path)
    if not os.path.exists(dir):
        os.makedirs(dir)


# 更新时间并在 GUI 界面上显示当前的时间


def tick():
    time_string = time.strftime("%H:%M:%S")
    clock.config(text=time_string)
    clock.after(200, tick)


# 弹出窗口，提供联系信息
def contact():
    mess._show(
        title="Contact us", message="Please contact us on : 'xxxxxxxxxxxxx@gmail.com' "
    )


###################################################################################


def check_haarcascadefile():
    exists = os.path.isfile("haarcascade_frontalface_default.xml")
    if exists:
        pass
    else:
        mess._show(title="Some file missing", message="Please contact us for help")
        window.destroy()


# 处理密码的保存和更改
def save_pass():
    assure_path_exists("TrainingImageLabel/")
    exists1 = os.path.isfile("TrainingImageLabel\psd.txt")
    if exists1:
        tf = open("TrainingImageLabel\psd.txt", "r")
        key = tf.read()
    else:
        master.destroy()
        new_pas = tsd.askstring(
            "Old Password not found", "Please enter a new password below", show="*"
        )
        if new_pas == None:
            mess._show(
                title="No Password Entered",
                message="Password not set!! Please try again",
            )
        else:
            tf = open("TrainingImageLabel\psd.txt", "w")
            tf.write(new_pas)
            mess._show(
                title="Password Registered",
                message="New password was registered successfully!!",
            )
            return
    op = old.get()
    newp = new.get()
    nnewp = nnew.get()
    if op == key:
        if newp == nnewp:
            txf = open("TrainingImageLabel\psd.txt", "w")
            txf.write(newp)
        else:
            mess._show(title="Error", message="Confirm new password again!!!")
            return
    else:
        mess._show(title="Wrong Password", message="Please enter correct old password.")
        return
    mess._show(title="Password Changed", message="Password changed successfully!!")
    master.destroy()


###################################################################################


def change_pass():
    global master
    master = tk.Tk()
    master.geometry("400x160")
    master.resizable(False, False)
    master.title("Change Password")
    master.configure(background="white")
    lbl4 = tk.Label(
        master, text="    Enter Old Password", bg="white", font=("times", 12, " bold ")
    )
    lbl4.place(x=10, y=10)
    global old
    old = tk.Entry(
        master,
        width=25,
        fg="black",
        relief="solid",
        font=("times", 12, " bold "),
        show="*",
    )
    old.place(x=180, y=10)
    lbl5 = tk.Label(
        master, text="   Enter New Password", bg="white", font=("times", 12, " bold ")
    )
    lbl5.place(x=10, y=45)
    global new
    new = tk.Entry(
        master,
        width=25,
        fg="black",
        relief="solid",
        font=("times", 12, " bold "),
        show="*",
    )
    new.place(x=180, y=45)
    lbl6 = tk.Label(
        master, text="Confirm New Password", bg="white", font=("times", 12, " bold ")
    )
    lbl6.place(x=10, y=80)
    global nnew
    nnew = tk.Entry(
        master,
        width=25,
        fg="black",
        relief="solid",
        font=("times", 12, " bold "),
        show="*",
    )
    nnew.place(x=180, y=80)
    cancel = tk.Button(
        master,
        text="Cancel",
        command=master.destroy,
        fg="black",
        bg="red",
        height=1,
        width=25,
        activebackground="white",
        font=("times", 10, " bold "),
    )
    cancel.place(x=200, y=120)
    save1 = tk.Button(
        master,
        text="Save",
        command=save_pass,
        fg="black",
        bg="#3ece48",
        height=1,
        width=25,
        activebackground="white",
        font=("times", 10, " bold "),
    )
    save1.place(x=10, y=120)
    master.mainloop()


# 创建一个窗口让用户更改密码


def psw():
    assure_path_exists("TrainingImageLabel/")
    exists1 = os.path.isfile("TrainingImageLabel\psd.txt")
    if exists1:
        tf = open("TrainingImageLabel\psd.txt", "r")
        key = tf.read()
    else:
        new_pas = tsd.askstring(
            "Old Password not found", "Please enter a new password below", show="*"
        )
        if new_pas == None:
            mess._show(
                title="No Password Entered",
                message="Password not set!! Please try again",
            )
        else:
            tf = open("TrainingImageLabel\psd.txt", "w")
            tf.write(new_pas)
            mess._show(
                title="Password Registered",
                message="New password was registered successfully!!",
            )
            return
    password = tsd.askstring("Password", "Enter Password", show="*")
    if password == key:
        TrainImages()
    elif password == None:
        pass
    else:
        mess._show(title="Wrong Password", message="You have entered wrong password")


######################################################################################


def clear():
    txt.delete(0, "end")
    res = "1)Take Images  >>>  2)Save Profile"
    message1.configure(text=res)


def clear2():
    txt2.delete(0, "end")
    res = "1)Take Images  >>>  2)Save Profile"
    message1.configure(text=res)


#######################################################################################


def TakeImages():
    check_haarcascadefile()
    columns = ["SERIAL NO.", "", "ID", "", "NAME"]
    assure_path_exists("StudentDetails/")
    assure_path_exists("TrainingImage/")
    serial = 0
    exists = os.path.isfile("StudentDetails\StudentDetails.csv")
    if exists:
        with open("StudentDetails\StudentDetails.csv", "r") as csvFile1:
            reader1 = csv.reader(csvFile1)
            for l in reader1:
                serial = serial + 1
        serial = serial // 2
        csvFile1.close()
    else:
        with open("StudentDetails\StudentDetails.csv", "a+") as csvFile1:
            writer = csv.writer(csvFile1)
            writer.writerow(columns)
            serial = 1
        csvFile1.close()

    Id = txt.get()
    name = txt2.get()
    if (name.isalpha()) or (" " in name):
        cam = cv2.VideoCapture(0)
        harcascadePath = "haarcascade_frontalface_default.xml"
        detector = cv2.CascadeClassifier(harcascadePath)

        # 获取当前脚本文件的目录
        current_dir = os.path.dirname(os.path.abspath(__file__))

        # 拼接出 dlib 特征点预测模型的绝对路径
        predictor_path = os.path.join(
            current_dir, "shape_predictor_68_face_landmarks.dat"
        )

        # 使用 dlib 加载人脸特征点预测模型和人脸检测器
        predictor = dlib.shape_predictor(predictor_path)
        face_detector = dlib.get_frontal_face_detector()

        sampleNum = 0
        while True:
            ret, img = cam.read()
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)  # 将图片转换为灰度图像

            # **直方图均衡化**
            gray = cv2.equalizeHist(gray)  # 对灰度图像进行直方图均衡化

            # 使用 cv2 进行检测人脸
            faces = detector.detectMultiScale(gray, 1.3, 5)

            # 使用 dlib 检测人脸
            dlib_faces = face_detector(gray)

            for face in dlib_faces:
                # 获取人脸的特征点
                shape = predictor(gray, face)

                # 将人脸关键点转换为 numpy 数组
                points = []
                for i in range(0, 68):
                    points.append((shape.part(i).x, shape.part(i).y))

                # 提取眼睛、鼻子等特征点，用于对齐
                left_eye = points[36:42]  # 左眼
                right_eye = points[42:48]  # 右眼
                nose = points[27:36]  # 鼻子
                mouth = points[48:60]  # 嘴巴

                # 获取眼睛位置，计算眼睛之间的中心点
                left_eye_center = np.mean(left_eye, axis=0)
                right_eye_center = np.mean(right_eye, axis=0)

                # 计算眼睛之间的角度
                dx = right_eye_center[0] - left_eye_center[0]
                dy = right_eye_center[1] - left_eye_center[1]
                angle = np.degrees(np.arctan2(dy, dx))

                # 获取仿射变换矩阵，旋转人脸
                eyes_center = (
                    (left_eye_center[0] + right_eye_center[0]) // 2,
                    (left_eye_center[1] + right_eye_center[1]) // 2,
                )

                # 旋转矩阵
                rotation_matrix = cv2.getRotationMatrix2D(eyes_center, angle, 1)
                aligned_face = cv2.warpAffine(
                    gray, rotation_matrix, (gray.shape[1], gray.shape[0])
                )

                # 获取对齐后的人脸区域 (确保边界不越界)
                h, w = aligned_face.shape
                y, x = int(face.top()), int(face.left())
                h = int(face.bottom() - face.top())
                w = int(face.right() - face.left())

                # 对齐后裁剪人脸区域
                gray_aligned = aligned_face[y : y + h, x : x + w]

                # incrementing sample number
                sampleNum = sampleNum + 1
                # saving the captured face in the dataset folder TrainingImage
                cv2.imwrite(
                    "TrainingImage\ "
                    + name
                    + "."
                    + str(serial)
                    + "."
                    + Id
                    + "."
                    + str(sampleNum)
                    + ".jpg",
                    gray_aligned,
                )
                # display the frame
                cv2.imshow("Taking Images", img)

            # wait for 100 milliseconds
            if cv2.waitKey(100) & 0xFF == ord("q"):
                break
            # break if the sample number is more than 100
            elif sampleNum > 200:
                break

        cam.release()
        cv2.destroyAllWindows()
        res = "Images Taken for ID : " + Id
        row = [serial, "", Id, "", name]
        with open("StudentDetails\StudentDetails.csv", "a+") as csvFile:
            writer = csv.writer(csvFile)
            writer.writerow(row)
        csvFile.close()
        message1.configure(text=res)
    else:
        if name.isalpha() == False:
            res = "Enter Correct name"
            message.configure(text=res)


# 训练面部识别模型 并保存训练好的模型到文件


# 保存特征向量
def save_face_encoding(name, img_path):
    img = face_recognition.load_image_file(img_path)  # 加载图片
    encodings = face_recognition.face_encodings(img)  # 获取128维特征

    if len(encodings) == 0:
        print(f"No face found in {img_path}")
        return None

    encoding = encodings[0]  # 取第一个（如果有多个人脸，暂时只取第一个）

    # 如果已有特征数据，加载数据，否则创建新文件
    if os.path.exists("TrainingImageLabel/Trainner.json"):
        with open("TrainingImageLabel/Trainner.json", "r") as f:
            data = json.load(f)
    else:
        data = {"encodings": [], "names": []}

    data["encodings"].append(encoding.tolist())  # 将特征向量保存为列表
    data["names"].append(name)  # 保存姓名

    # 将数据保存到文件
    with open("TrainingImageLabel/Trainner.json", "w") as f:
        json.dump(data, f)


# 训练人脸识别模型，保存特征向量
def TrainImages():
    check_haarcascadefile()
    assure_path_exists("TrainingImageLabel/")

    # 存储所有的特征向量和姓名
    faces, names = getImagesAndLabels("TrainingImage")
    data = {"encodings": faces, "names": names}

    # 保存到文件
    with open("TrainingImageLabel/Trainner.json", "w") as f:
        json.dump(data, f)

    res = "Profile Saved Successfully"
    message1.configure(text=res)
    message.configure(text="Total Registrations till now  : " + str(len(names)))


# 从指定的文件夹路径中读取所有的图像文件，并提取人脸特征
def getImagesAndLabels(path):
    imagePaths = [os.path.join(path, f) for f in os.listdir(path)]
    faces = []  # 存储所有的128维人脸特征
    names = []  # 存储姓名

    for imagePath in imagePaths:
        pilImage = Image.open(imagePath).convert("RGB")  # 加载并转换为RGB模式
        imageNp = np.array(pilImage)  # 转换为numpy数组

        # 提取图像中的人脸特征向量
        encodings = face_recognition.face_encodings(imageNp)

        if len(encodings) > 0:
            faces.append(encodings[0])  # 获取第一个人脸的128维特征向量
            name = os.path.split(imagePath)[-1].split(".")[1]  # 从文件名中提取姓名
            names.append(name)

    return faces, names


# 在检测到人脸后进行识别和匹配
def TrackImages():
    check_haarcascadefile()
    assure_path_exists("Attendance/")
    assure_path_exists("StudentDetails/")

    if CLASS_NUM == 0:
        mess._show(
            title="Model Missing",
            message="请先运行训练脚本，生成 CNN 模型和 id_map.json！",
        )
        return

    harcascadePath = "haarcascade_frontalface_default.xml"
    faceCascade = cv2.CascadeClassifier(harcascadePath)
    cam = cv2.VideoCapture(0)
    font = cv2.FONT_HERSHEY_SIMPLEX

    exists1 = os.path.isfile("StudentDetails/StudentDetails.csv")
    if exists1:
        df = pd.read_csv("StudentDetails/StudentDetails.csv")
    else:
        mess._show(
            title="Details Missing",
            message="Students details are missing, please check!",
        )
        cam.release()
        cv2.destroyAllWindows()
        window.destroy()

    while True:
        ret, im = cam.read()
        gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        faces = faceCascade.detectMultiScale(gray, 1.2, 5)

        for x, y, w, h in faces:
            cv2.rectangle(im, (x, y), (x + w, y + h), (225, 0, 0), 2)
            face_img = im[y : y + h, x : x + w]

            if face_img.size == 0:
                continue

            face_img = cv2.resize(face_img, (SIZE, SIZE))
            face_img = face_img.astype(np.float32) / 255.0
            face_batch = np.expand_dims(face_img, axis=0)  # [1,64,64,3]

            # 调用你训练好的 CNN 模型
            logits, preds = validate(face_batch, MODEL_PATH, CLASS_NUM)
            pred_idx = int(preds[0])
            stu_id = ID_LIST[pred_idx]  # 预测出的学号/ID

            # 也可以用 df 根据学号查姓名，这里先显示学号
            name = str(stu_id)

            cv2.putText(im, name, (x, y + h), font, 1, (255, 255, 255), 2)

        cv2.imshow("Taking Attendance (CNN)", im)
        if cv2.waitKey(1) == ord("q"):
            break

    cam.release()
    cv2.destroyAllWindows()


######################################## USED STUFFS ############################################

global key
key = ""

ts = time.time()
date = datetime.datetime.fromtimestamp(ts).strftime("%d-%m-%Y")
day, month, year = date.split("-")

mont = {
    "01": "January",
    "02": "February",
    "03": "March",
    "04": "April",
    "05": "May",
    "06": "June",
    "07": "July",
    "08": "August",
    "09": "September",
    "10": "October",
    "11": "November",
    "12": "December",
}

######################################## GUI FRONT-END ###########################################

window = tk.Tk()
window.geometry("1280x720")
window.resizable(True, False)
window.title("Attendance System")
window.configure(background="#262523")

frame1 = tk.Frame(window, bg="#00aeff")
frame1.place(relx=0.11, rely=0.17, relwidth=0.39, relheight=0.80)

frame2 = tk.Frame(window, bg="#00aeff")
frame2.place(relx=0.51, rely=0.17, relwidth=0.38, relheight=0.80)

message3 = tk.Label(
    window,
    text="Face Recognition Based Attendance System",
    fg="white",
    bg="#262523",
    width=55,
    height=1,
    font=("times", 29, " bold "),
)
message3.place(x=10, y=10)

frame3 = tk.Frame(window, bg="#c4c6ce")
frame3.place(relx=0.52, rely=0.09, relwidth=0.09, relheight=0.07)

frame4 = tk.Frame(window, bg="#c4c6ce")
frame4.place(relx=0.36, rely=0.09, relwidth=0.16, relheight=0.07)

datef = tk.Label(
    frame4,
    text=day + "-" + mont[month] + "-" + year + "  |  ",
    fg="orange",
    bg="#262523",
    width=55,
    height=1,
    font=("times", 22, " bold "),
)
datef.pack(fill="both", expand=1)

clock = tk.Label(
    frame3, fg="orange", bg="#262523", width=55, height=1, font=("times", 22, " bold ")
)
clock.pack(fill="both", expand=1)
tick()

head2 = tk.Label(
    frame2,
    text="                       For New Registrations                       ",
    fg="black",
    bg="#3ece48",
    font=("times", 17, " bold "),
)
head2.grid(row=0, column=0)

head1 = tk.Label(
    frame1,
    text="                       For Already Registered                       ",
    fg="black",
    bg="#3ece48",
    font=("times", 17, " bold "),
)
head1.place(x=0, y=0)

lbl = tk.Label(
    frame2,
    text="Enter ID",
    width=20,
    height=1,
    fg="black",
    bg="#00aeff",
    font=("times", 17, " bold "),
)
lbl.place(x=80, y=55)

txt = tk.Entry(frame2, width=32, fg="black", font=("times", 15, " bold "))
txt.place(x=30, y=88)

lbl2 = tk.Label(
    frame2,
    text="Enter Name",
    width=20,
    fg="black",
    bg="#00aeff",
    font=("times", 17, " bold "),
)
lbl2.place(x=80, y=140)

txt2 = tk.Entry(frame2, width=32, fg="black", font=("times", 15, " bold "))
txt2.place(x=30, y=173)

message1 = tk.Label(
    frame2,
    text="1)Take Images  >>>  2)Save Profile",
    bg="#00aeff",
    fg="black",
    width=39,
    height=1,
    activebackground="yellow",
    font=("times", 15, " bold "),
)
message1.place(x=7, y=230)

message = tk.Label(
    frame2,
    text="",
    bg="#00aeff",
    fg="black",
    width=39,
    height=1,
    activebackground="yellow",
    font=("times", 16, " bold "),
)
message.place(x=7, y=450)

lbl3 = tk.Label(
    frame1,
    text="Attendance",
    width=20,
    fg="black",
    bg="#00aeff",
    height=1,
    font=("times", 17, " bold "),
)
lbl3.place(x=100, y=115)

res = 0
exists = os.path.isfile("StudentDetails\StudentDetails.csv")
if exists:
    with open("StudentDetails\StudentDetails.csv", "r") as csvFile1:
        reader1 = csv.reader(csvFile1)
        for l in reader1:
            res = res + 1
    res = (res // 2) - 1
    csvFile1.close()
else:
    res = 0
message.configure(text="Total Registrations till now  : " + str(res))

##################### MENUBAR #################################

menubar = tk.Menu(window, relief="ridge")
filemenu = tk.Menu(menubar, tearoff=0)
filemenu.add_command(label="Change Password", command=change_pass)
filemenu.add_command(label="Contact Us", command=contact)
filemenu.add_command(label="Exit", command=window.destroy)
menubar.add_cascade(label="Help", font=("times", 29, " bold "), menu=filemenu)

################## TREEVIEW ATTENDANCE TABLE ####################

tv = ttk.Treeview(frame1, height=13, columns=("name", "date", "time"))
tv.column("#0", width=82)
tv.column("name", width=130)
tv.column("date", width=133)
tv.column("time", width=133)
tv.grid(row=2, column=0, padx=(0, 0), pady=(150, 0), columnspan=4)
tv.heading("#0", text="ID")
tv.heading("name", text="NAME")
tv.heading("date", text="DATE")
tv.heading("time", text="TIME")

###################### SCROLLBAR ################################

scroll = ttk.Scrollbar(frame1, orient="vertical", command=tv.yview)
scroll.grid(row=2, column=4, padx=(0, 100), pady=(150, 0), sticky="ns")
tv.configure(yscrollcommand=scroll.set)

###################### BUTTONS ##################################

clearButton = tk.Button(
    frame2,
    text="Clear",
    command=clear,
    fg="black",
    bg="#ea2a2a",
    width=11,
    activebackground="white",
    font=("times", 11, " bold "),
)
clearButton.place(x=335, y=86)
clearButton2 = tk.Button(
    frame2,
    text="Clear",
    command=clear2,
    fg="black",
    bg="#ea2a2a",
    width=11,
    activebackground="white",
    font=("times", 11, " bold "),
)
clearButton2.place(x=335, y=172)
takeImg = tk.Button(
    frame2,
    text="Take Images",
    command=TakeImages,
    fg="white",
    bg="blue",
    width=34,
    height=1,
    activebackground="white",
    font=("times", 15, " bold "),
)
takeImg.place(x=30, y=300)
trainImg = tk.Button(
    frame2,
    text="Save Profile",
    command=psw,
    fg="white",
    bg="blue",
    width=34,
    height=1,
    activebackground="white",
    font=("times", 15, " bold "),
)
trainImg.place(x=30, y=380)
trackImg = tk.Button(
    frame1,
    text="Take Attendance",
    command=TrackImages,
    fg="black",
    bg="yellow",
    width=35,
    height=1,
    activebackground="white",
    font=("times", 15, " bold "),
)
trackImg.place(x=30, y=50)
quitWindow = tk.Button(
    frame1,
    text="Quit",
    command=window.destroy,
    fg="black",
    bg="red",
    width=35,
    height=1,
    activebackground="white",
    font=("times", 15, " bold "),
)
quitWindow.place(x=30, y=450)

# 添加“重置数据”按钮
reset_button = tk.Button(
    frame2,
    text="Reset Data",
    command=reset_data,  # 绑定 reset_data 函数
    fg="black",
    bg="red",
    width=34,
    height=1,
    activebackground="white",
    font=("times", 15, " bold "),
)
reset_button.place(x=30, y=510)  # 设置按钮位置，y 坐标值调高一点，避免与其他按钮重叠

##################### END ######################################

window.configure(menu=menubar)
window.mainloop()

####################################################################################################
