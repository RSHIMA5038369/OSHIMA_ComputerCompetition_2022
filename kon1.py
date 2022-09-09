import keras
from keras.layers import Activation, Conv2D, Dense, Flatten, MaxPooling2D
from keras.models import Sequential, load_model
from keras.utils.np_utils import to_categorical
from keras import optimizers
from keras.layers import Dense, Dropout, Flatten, Input, BatchNormalization
from keras.models import Model, Sequential
from tensorflow.python.keras.models import load_model
from tensorflow.python.client import device_lib
from pydub import AudioSegment
from spec_augment import SpecAugment
from numba import jit
import matplotlib.pyplot as plt
import numpy as np
import cv2
import os
import librosa
import librosa.display
import glob
import random
import shutil


J_label=[]
E_label=[]

J_tes_label=[]
E_tes_label=[]

sound=[]

cut_sound=[]

x_train=[]
y_train=[]
x_test=[]
y_test=[]

path_E_wav=".\JKspeech\\"
path_J_wav=".\JKspeech\\"
path_E_img=".\StudyData\E"
path_J_img=".\StudyData\J"

mix_voice_dir='.\mix_voice\\'

#ラベルの設定
for i in range(44):
    J_label.append("J"+str(i+1).zfill(2))
    E_label.append("E"+str(i+1).zfill(2))
    J_tes_label.append("J"+str(i+1).zfill(2)+"_tes")
    E_tes_label.append("E"+str(i+1).zfill(2)+"_tes")
    

#合成音声のやつ
    
#3～20の間でランダムに抽出した音声
#voice_name=[]
#tmp=[]

#for i in range(100):
#    mix_voice_dir='.\mix_voice\\'

#    for j in range(random.randint(3,20)):

#        if random.randint(0,1)==0:
#            E=E_label[random.randint(0,43)]
#            if set(tmp)==set(E):
#                j=j-1
#                break

#            voice=AudioSegment.from_file('.\JKspeech\\'+E+'.wav', format='wav')

#            if j==0:
#                r=random.randint(0,10)
#                mix_voice=voice.overlay(voice,position=0.00002083*r)

#            else:
#                r=random.randint(0,10)
#                mix_voice=mix_voice.overlay(voice,position=0.00002083*r)
                
#            tmp.append(E)
#            mix_voice_dir=mix_voice_dir+E

#        else:
#            J=J_label[random.randint(0,43)]
#            if set(tmp)==set(J):
#                j=j-1
#                break

#            voice=AudioSegment.from_file('.\JKspeech\\'+J+'.wav', format='wav')

#            if j==0:
#                r=random.randint(0,10)
#                mix_voice=voice.overlay(voice,position=0.00002083*r)

#            else:
#                r=random.randint(0,10)
#                mix_voice=mix_voice.overlay(voice,position=0.00002083*r)
            
#            tmp.append(J)
#            mix_voice_dir=mix_voice_dir+J
            

#    for k in range(i):
#        if set(voice_name[k])==set(tmp):
#            i=i-1
#            break

#    voice_name.append(tmp)
    
#    mix_voice.export(mix_voice_dir+'.wav', format = "wav")

#ここからは2つの音声の組み合わせを全てやってみる



#voice_label=[]
#voice_label[len(voice_label):len(voice_label)]=E_label
#voice_label[len(voice_label):len(voice_label)]=J_label

#k=1

#for i in range(88):
#    voice_name=[]

#    voice1=AudioSegment.from_file('.\JKspeech\\'+voice_label[i]+'.wav', format='wav')
    
    
#    for j in range(k,88):
#        mix_voice_dir='.\mix_voice\\'
#        mix_voice_dir=mix_voice_dir+voice_label[i]

#        voice2=AudioSegment.from_file('.\JKspeech\\'+voice_label[j]+'.wav', format='wav')
        
#        mix_voice_dir=mix_voice_dir+voice_label[j]
            
        
#        mix_voice=voice1.overlay(voice2)
#        mix_voice.export(mix_voice_dir+'.wav', format = "wav")

#    k=k+1



##音声読み込み、分割(英語)
#for i in range(len(E_label)):
#    time1=0    #分割開始地点
#    time2=500  #分割終了地点

#    #データ読み込み、音声再生時間の取得
#    audio_data = AudioSegment.from_file(path_E_wav+E_label[i]+'.wav', format='wav')
#    time = audio_data.duration_seconds

#    #0.5秒ごとに分割
#    for j in range(int(time/0.5)+1):
#        audio_cut=audio_data[time1:time2]
#        time1=time1+500
#        time2=time2+500

#        #分割したwavファイルを任意の場所に保存
#        audio_cut.export('.\cut_voice\\'+E_label[i]+"_"+str(j+1).zfill(2)+"_cut.wav", format = "wav")

##音声読み込み、分割(日本語)
#for i in range(len(J_label)):
#    time1=0
#    time2=500

#    audio_data = AudioSegment.from_file(path_J_wav+J_label[i]+'.wav', format='wav')
#    time = audio_data.duration_seconds

#    for j in range(int(time/0.5)+1):
#        audio_cut=audio_data[time1:time2]
#        time1=time1+500
#        time2=time2+500

#        audio_cut.export('.\cut_voice\\'+J_label[i]+"_"+str(j+1).zfill(2)+"_cut.wav", format = "wav")

##音声読み込み、分割(合成音声) 
#dir=glob.glob(".\mix_voice\\*.wav")
#path=[]

#for i in range(len(dir)):
#    time1=0
#    time2=500

#    audio_data = AudioSegment.from_file(dir[i], format='wav')
#    time = audio_data.duration_seconds

#    for j in range(int(time/0.5)+1):
#        audio_cut=audio_data[time1:time2]
#        time1=time1+500
#        time2=time2+500

#        basename = os.path.basename(dir[i])
#        path=os.path.splitext(basename)
#        audio_cut.export(".\mix_voice_cut\\"+path[0]+"_"+str(j+1).zfill(2)+"_cut.wav", format = "wav")

 


##メルスペクトログラム画像に変換
#@jit
#def mel(filename,x,fs):
#    #cut_sound=glob.glob(".\cut_voice\*")

#    #x,fs=librosa.load(".\cut_voice\E10_1_cut.wav",sr=48000)

#    stft = np.abs(librosa.stft(x, n_fft=1024, hop_length=128))
#    log_stft = librosa.power_to_db(stft)
#    melsp = librosa.feature.melspectrogram(S=log_stft,n_mels=128)
#    librosa.display.specshow(melsp, sr=fs)

#    plt.title(filename)
#    plt.savefig(".\mix_voice_mel\\"+filename+".png")
#    #plt.show()




##音声にホワイトノイズを付与→画像変換
#def white_noise(cut_sound,filename):
#    x,fs=librosa.load(cut_sound,sr=48000)
#    wn_sound=np.random.randn(len(x))*0.005+x
  
#    mel(os.path.splitext(filename),wn_sound,fs)

#sound='.\mix_voice\problem.wav'
#x,fs=librosa.load(sound,sr=48000)
#file_name=os.path.basename(sound)
#mel(file_name,x,fs)


voice_label=[]
voice_label[len(voice_label):len(voice_label)]=E_label
voice_label[len(voice_label):len(voice_label)]=J_label


#音声を画像に変換するための準備用

#cut_sound=glob.glob(".\mix_voice_cut\*.wav")
#i=0
#for i in range(43115,len(cut_sound)):
#    x,fs=librosa.load(cut_sound[i],sr=48000)

#    file_name=os.path.basename(cut_sound[i])
#    mel(file_name,x,fs)
#    #white_noise(cut_sound[i],file_name)
 


##画像サイズ縮小(学習データ)
#def img_resize(img):
#    width=img.shape[0]
#    height=img.shape[1]
#    img_resized=cv2.resize(img,(320,240))
    
#    return img_resized



#ファイル分類用

cut_sound=glob.glob(".\mix_voice_mel\*.png")
i=0
for i in range(14,19):#len(voice_label))
    cut_sound=glob.glob(".\mix_voice_mel\*.png") 

    for j in range(len(cut_sound)):
        if voice_label[i] in cut_sound[j]:
            file_name=os.path.basename(cut_sound[j])
            os.rename(".\mix_voice_mel\\"+file_name, '.\mix_voice_mel\\'+voice_label[i]+'\\'+file_name)

            for k in range(i+1,len(voice_label)):
                if voice_label[k] in cut_sound[j]:
                    shutil.copyfile('.\mix_voice_mel\\'+voice_label[i]+'\\'+file_name, '.\mix_voice_mel\\'+voice_label[k]+'\\'+file_name)
                    #break


@jit
def make_data_set():
    #学習用データセットの作成
    dir=".\\cut_mel\\"
    training=[]

    for i,label in enumerate(voice_label):
        path=os.path.join(dir,label)

        for k in os.listdir(path):
            img= cv2.imread(os.path.join(path, k))
            #print(img.shape)
            #img=img_resize(img)
            training.append([img, i])


    for i, j in training:
        x_train.append(i)
        y_train.append(j)

    x_train = np.array(x_train)
    y_train = np.array(y_train)
    y_train = y_train.T
    y_train = to_categorical(y_train)



    #テスト用データセットの作成
    dir=".\\cut_mel\\"
    voice_tes_label=[]
    voice_tes_label[len(voice_tes_label):len(voice_tes_label)]=E_tes_label
    voice_tes_label[len(voice_tes_label):len(voice_tes_label)]=J_tes_label
    test=[]

    
    for i,j in enumerate(voice_tes_label):
        path=os.path.join(dir,j)
    
        for k in os.listdir(path):
            img= cv2.imread(os.path.join(path, k))
            #print(img.shape)
            #img=img_resize(img)
            test.append([img, i])

    for i, j in test:
        x_test.append(i)
        y_test.append(j)

    x_test = np.array(x_test)
    y_test = np.array(y_test)
    y_test = y_test.T
    y_test = to_categorical(y_test)



#make_data_set()
##setmodel
#model = Sequential()

##SpecAugment、スペクトル画像にマスキングを行いうことで
##学習データとしてより効果的らしい。
#model.add(SpecAugment(freq_mask_param=3,time_mask_param=5,n_freq_mask=5,n_time_mask=5,mask_value=0))


##2次元畳み込み層
#model.add(Conv2D(input_shape=(480, 640, 3),filters=64, kernel_size=(3,3), strides=(1, 1), padding="same"))
#model.add(Activation("relu"))
#model.add(Conv2D(filters=64, kernel_size=(3, 3), strides=(1, 1), padding="same"))
#model.add(Activation("relu"))
#model.add(Conv2D(filters=64, kernel_size=(3, 3), strides=(1, 1), padding="same"))
#model.add(Activation("relu"))
#model.add(Conv2D(filters=64, kernel_size=(3, 3), strides=(1, 1), padding="same"))
#model.add(Activation("relu"))

#model.add(MaxPooling2D(pool_size=(2,2)))

#model.add(Conv2D(filters=32, kernel_size=(3, 3), strides=(1, 1), padding="same"))
#model.add(Activation("relu"))
#model.add(Conv2D(filters=32, kernel_size=(3, 3), strides=(1, 1), padding="same"))
#model.add(Activation("relu"))
#model.add(Conv2D(filters=32, kernel_size=(3, 3), strides=(1, 1), padding="same"))
#model.add(Activation("relu"))
#model.add(Conv2D(filters=32, kernel_size=(3, 3), strides=(1, 1), padding="same"))
#model.add(Activation("relu"))

#model.add(MaxPooling2D(pool_size=(2,2)))

#model.add(Conv2D(filters=16, kernel_size=(3,3), strides=(1,1), padding="same"))
#model.add(Activation("relu"))
#model.add(Conv2D(filters=16, kernel_size=(3,3), strides=(1,1), padding="same"))
#model.add(Activation("relu"))
#model.add(Conv2D(filters=16, kernel_size=(3,3), strides=(1,1), padding="same"))
#model.add(Activation("relu"))
#model.add(Conv2D(filters=16, kernel_size=(3,3), strides=(1,1), padding="same"))
#model.add(Activation("relu"))
#model.add(Dropout(0.2))

#model.add(MaxPooling2D(pool_size=(2,2)))

#model.add(Conv2D(filters=8, kernel_size=(3,3), strides=(1,1), padding="same"))
#model.add(Activation("relu"))
#model.add(Conv2D(filters=8, kernel_size=(3,3), strides=(1,1), padding="same"))
#model.add(Activation("relu"))
#model.add(Conv2D(filters=8, kernel_size=(3,3), strides=(1,1), padding="same"))
#model.add(Activation("relu"))
#model.add(Conv2D(filters=8, kernel_size=(3,3), strides=(1,1), padding="same"))
#model.add(Activation("relu"))

#model.add(MaxPooling2D(pool_size=(2,2)))

#model.add(Flatten())
#model.add(Dense(1024))
#model.add(Activation("relu"))
#model.add(Dense(516))
#model.add(Activation("relu"))
#model.add(Dense(128))
#model.add(Activation('relu'))
#model.add(BatchNormalization())
#model.add(Dropout(0.5))


#model.add(Dense(88))


#model.add(Activation('softmax'))


#model.compile(optimizer='adam', loss='categorical_crossentropy',metrics=['accuracy'])
##model.summary()

#model.fit(x_train,y_train, epochs=50,validation_split=0.2)

#model.save('kon1.h5')
#model.summary()

##学習時の正答率や損失率(正解との誤差)を表示
#score = model.evaluate(x_test, y_test, verbose=1)
#print()
#print("Test loss:", score[0])
#print("Test accuracy:", score[1])

    
##推論
#img=[]

#label=[]
#label[len(label):len(label)]=E_label
#label[len(label):len(label)]=J_label

##動作確認用
##read = cv2.imread('.\mix_voice_mel\problem.wav.png')
##img.append(read)
##img = np.array(img)


##とりあえずE01,E02,E03の合成音声でやってみる
#mix_cut_img=glob.glob(".\mix_voice_mel\*.png")
#i=0
#for i in range(len(mix_cut_img)):
#    read = cv2.imread(mix_cut_img[i])
#    read=img_resize(read)
#    img.append(read)
   
#img = np.array(img)

#model = keras.models.load_model(".\kon1.h5")
#prediction=model.predict(img)

#print(prediction)

##for i in range(len(prediction)):
##    print(prediction[i])
##    #print(prediction[i].argmax())
##    #print(label[prediction[i].argmax()])

##    for j,k in enumerate(prediction[i].argsort()):
##        print(label[k])
##    print()