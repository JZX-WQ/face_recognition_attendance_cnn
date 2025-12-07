# cnn_model.py
import tensorflow.compat.v1 as tf

tf.disable_eager_execution()
import logging as log
import numpy as np

# 输入图片大小
SIZE = 64

# 这几个是全局 placeholder，会在 train / validate 中用到
x_data = tf.placeholder(tf.float32, [None, SIZE, SIZE, 3])
y_data = tf.placeholder(tf.float32, [None, None])

keep_prob_5 = tf.placeholder(tf.float32)
keep_prob_75 = tf.placeholder(tf.float32)


def weightVariable(shape):
    init = tf.random_normal(shape, stddev=0.01)
    return tf.Variable(init)


def biasVariable(shape):
    init = tf.random_normal(shape)
    return tf.Variable(init)


def conv2d(x, W):
    return tf.nn.conv2d(x, W, strides=[1, 1, 1, 1], padding="SAME")


def maxPool(x):
    return tf.nn.max_pool(x, ksize=[1, 2, 2, 1], strides=[1, 2, 2, 1], padding="SAME")


def dropout(x, keep):
    return tf.nn.dropout(x, keep)


def cnnLayer(classnum):
    """
    简单的3层卷积 + 全连接，用于人脸多分类
    输出: [batch, classnum] 的 logits
    """
    # 第1层卷积
    W1 = weightVariable([3, 3, 3, 32])
    b1 = biasVariable([32])
    conv1 = tf.nn.relu(conv2d(x_data, W1) + b1)
    pool1 = maxPool(conv1)
    drop1 = dropout(pool1, keep_prob_5)

    # 第2层卷积
    W2 = weightVariable([3, 3, 32, 64])
    b2 = biasVariable([64])
    conv2 = tf.nn.relu(conv2d(drop1, W2) + b2)
    pool2 = maxPool(conv2)
    drop2 = dropout(pool2, keep_prob_5)

    # 第3层卷积
    W3 = weightVariable([3, 3, 64, 64])
    b3 = biasVariable([64])
    conv3 = tf.nn.relu(conv2d(drop2, W3) + b3)
    pool3 = maxPool(conv3)
    drop3 = dropout(pool3, keep_prob_5)

    # 现在特征图大约是 8x8x64，原代码用的是 8*16*32=4096，数值上等于 8*8*64
    flat_dim = 8 * 16 * 32  # = 4096
    drop3_flat = tf.reshape(drop3, [-1, flat_dim])

    # 全连接层
    Wf = weightVariable([flat_dim, 512])
    bf = biasVariable([512])
    dense = tf.nn.relu(tf.matmul(drop3_flat, Wf) + bf)
    dropf = dropout(dense, keep_prob_75)

    # 输出层
    Wout = weightVariable([512, classnum])
    bout = biasVariable([classnum])
    out = tf.add(tf.matmul(dropf, Wout), bout)
    return out


def train(train_x, train_y, tfsavepath):
    """
    训练CNN模型并保存到 tfsavepath
    train_x: [N, 64,64,3]
    train_y: [N, num_classes] one-hot
    """
    log.debug("train")
    classnum = train_y.shape[1]
    out = cnnLayer(classnum)

    # softmax交叉熵损失
    cross_entropy = tf.reduce_mean(
        tf.nn.softmax_cross_entropy_with_logits(logits=out, labels=y_data)
    )
    train_step = tf.train.AdamOptimizer(0.01).minimize(cross_entropy)

    # 准确率
    correct = tf.equal(tf.argmax(out, 1), tf.argmax(y_data, 1))
    accuracy = tf.reduce_mean(tf.cast(correct, tf.float32))

    saver = tf.train.Saver()

    with tf.Session() as sess:
        sess.run(tf.global_variables_initializer())

        from sklearn.model_selection import train_test_split

        for batch_size in [64, 128]:
            print("-" * 20)
            print("本次训练 batch_size =", batch_size)
            num_batch = len(train_x) // batch_size

            # 每次尝试前都划分训练/验证集
            tx, vx, ty, vy = train_test_split(train_x, train_y, test_size=0.1)

            for num_epoch in range(10, 26):
                print("-" * 10)
                print("本次将进行 %s 个 epoch 的训练。" % num_epoch)
                for n in range(num_epoch):
                    # 打乱
                    r = np.random.permutation(len(tx))
                    tx = tx[r, :]
                    ty = ty[r, :]

                    for i in range(num_batch):
                        batch_x = tx[i * batch_size : (i + 1) * batch_size]
                        batch_y = ty[i * batch_size : (i + 1) * batch_size]

                        _, loss_val = sess.run(
                            [train_step, cross_entropy],
                            feed_dict={
                                x_data: batch_x,
                                y_data: batch_y,
                                keep_prob_5: 0.75,
                                keep_prob_75: 0.75,
                            },
                        )

                    acc_val = accuracy.eval(
                        {
                            x_data: vx,
                            y_data: vy,
                            keep_prob_5: 1.0,
                            keep_prob_75: 1.0,
                        }
                    )
                    print("epoch %d: loss=%.4f, acc=%.4f" % (n + 1, loss_val, acc_val))

                print(
                    "最后一轮结果: loss=%.4f, acc=%.4f (batch_size=%d, num_epoch=%d)"
                    % (loss_val, acc_val, batch_size, num_epoch)
                )

                # 早停条件
                if loss_val < 0.1 and acc_val > 0.9:
                    print("达到早停条件，停止训练。")
                    saver.save(sess, tfsavepath)
                    print("模型已保存到", tfsavepath)
                    return

        # 没达到条件也保存最后的模型
        saver.save(sess, tfsavepath)
        print("训练结束，模型已保存到", tfsavepath)


def validate(test_x, tfsavepath, classnum):
    """
    推理/验证
    test_x: [N,64,64,3]
    返回: (logits, preds)
    """
    # 重新建图，避免和训练图冲突
    tf.reset_default_graph()

    x = tf.placeholder(tf.float32, [None, SIZE, SIZE, 3])
    kp5 = tf.placeholder(tf.float32)
    kp75 = tf.placeholder(tf.float32)

    # 为了复用上面的结构，我们重新写一份简化版 cnnLayer
    def _cnn(x_in):
        W1 = weightVariable([3, 3, 3, 32])
        b1 = biasVariable([32])
        conv1 = tf.nn.relu(conv2d(x_in, W1) + b1)
        pool1 = maxPool(conv1)
        drop1 = dropout(pool1, kp5)

        W2 = weightVariable([3, 3, 32, 64])
        b2 = biasVariable([64])
        conv2 = tf.nn.relu(conv2d(drop1, W2) + b2)
        pool2 = maxPool(conv2)
        drop2 = dropout(pool2, kp5)

        W3 = weightVariable([3, 3, 64, 64])
        b3 = biasVariable([64])
        conv3 = tf.nn.relu(conv2d(drop2, W3) + b3)
        pool3 = maxPool(conv3)
        drop3 = dropout(pool3, kp5)

        flat_dim = 8 * 16 * 32
        flat = tf.reshape(drop3, [-1, flat_dim])
        Wf = weightVariable([flat_dim, 512])
        bf = biasVariable([512])
        dense = tf.nn.relu(tf.matmul(flat, Wf) + bf)
        dropf = dropout(dense, kp75)

        Wout = weightVariable([512, classnum])
        bout = biasVariable([classnum])
        out_logits = tf.add(tf.matmul(dropf, Wout), bout)
        return out_logits

    out = _cnn(x)
    preds = tf.argmax(out, 1)

    saver = tf.train.Saver()
    with tf.Session() as sess:
        saver.restore(sess, tfsavepath)
        logits_val, preds_val = sess.run(
            [out, preds],
            feed_dict={x: test_x, kp5: 1.0, kp75: 1.0},
        )
    return logits_val, preds_val
