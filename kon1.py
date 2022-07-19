import keras
from keras.layers import Activation, Conv2D, Dense, Flatten, MaxPooling2D
from keras.models import Sequential, load_model
from keras.utils.np_utils import to_categorical
from keras import optimizers
from keras.layers import Dense, Dropout, Flatten, Input, BatchNormalization
from keras.models import Model, Sequential
from keras.utils.np_utils import to_categorical
import numpy as np
import cv2
import os

x_train=[]
y_train=[]
x_test=[]
y_test=[]

path_E=".\StudyData\E"
path_J=".\StudyData\J"

def img_resize(img):
    width=img.shape[0]
    height=img.shape[1]
    img_resized=cv2.resize(img,(int(width*0.5),int(height*0.5)))

    return img_resized


#画像の読み込み
for i in range(1,44):
    if i<10:
        img=cv2.imread(path_J+'0'+str(i)+'.png')

    else:
        img=cv2.imread(path_J+str(i)+'.png')

    b,g,r=cv2.split(img)
    img=cv2.merge([r,g,b])

    img=img_resize(img)

    x_train.append(img)
    y_train.append(0)

for i in range(1,44):
    if i<10:
        img=cv2.imread(path_J+'0'+str(i)+'.png')
    
    else:
        img=cv2.imread(path_J+str(i)+'.png')
    b,g,r=cv2.split(img)
    img=cv2.merge([r,g,b])

    img=img_resize(img)

    x_train.append(img)
    y_train.append(0)

#テストデータ
img=cv2.imread('.\StudyData\E01,E02,E03.png')
b,g,r=cv2.split(img)
img=cv2.merge([r,g,b])

img=img_resize(img)

x_train.append(img)
y_train.append(0)

x_train = np.array(x_train)
y_train = np.array(y_train)
y_train = y_train.T
y_train = to_categorical(y_train)

#setmodel
model = Sequential()

model.add(Conv2D(input_shape=(500, 500, 3), filters=32, kernel_size=(3, 3), strides=(1, 1), padding="same"))
model.add(MaxPooling2D(pool_size=(2,2)))


model.add(Conv2D(filters=32, kernel_size=(2,2), strides=(1,1), padding="same"))
model.add(MaxPooling2D(pool_size=(2,2)))
model.add(Conv2D(filters=32, kernel_size=(2,2), strides=(1,1), padding="same"))
model.add(MaxPooling2D(pool_size=(2,2)))


model.add(Flatten())
model.add(Dense(256))
model.add(Activation("relu"))
model.add(Dense(128))
model.add(Activation('relu'))
model.add(BatchNormalization())
model.add(Dropout(0.5))
model.add(Dense(10))
model.add(Activation('softmax'))

#model = keras.Sequential([
#    keras.layers.Flatten(input_shape=(500,500,3 )),
#    keras.layers.Dense(128, activation='relu'),
#    keras.layers.Dense(10, activation='softmax')
#])

#model.compile(optimizer='adam', loss='categorical_crossentropy',metrics=['accuracy'])
#model.fit(x_train, y_train,epochs=5)

model.compile(optimizer='adam', loss='sparse_categorical_crossentropy',metrics=['accuracy'])
model.fit(x_train,y_train, epochs=29)

score = model.evaluate(x_train, y_train, verbose=1)
print()
print("Test loss:", score[0])
print("Test accuracy:", score[1])