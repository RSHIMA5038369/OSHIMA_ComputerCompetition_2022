#いろいろな変換を試す
import numpy as np
import pydub as pd
import matplotlib.pyplot as plt
import IPython as IP
import sounddevice as sd
from scipy import signal
from scipy import fftpack
from scipy import stats
from sklearn.decomposition import FastICA
import wave
import pywt
import sys
from typing import List, Tuple
import math
import random
from matplotlib import animation

FNUM=44 #ファイルを読み込む個数(最高44)
LNUM=2  #言語を読み込む個数
MNUM=2
MFNUM=20
MLNUM=2
fs = 48000.0 #サンプリング周波数
nframes=100 #フレームの総数
fesize=(15,10)  #図の大きさ
def binary2float(frames, length, sampwidth):
    if sampwidth==1:
        data = np.frombuffer(frames, dtype=np.uint8)
        data = data - 128
    elif sampwidth==2:
        data = np.frombuffer(frames, dtype=np.int16)
    elif sampwidth==3:
        a8 = np.frombuffer(frames, dtype=np.uint8)
        tmp = np.empty([length, 4], dtype=np.uint8)
        tmp[:, :sampwidth] = a8.reshape(-1, sampwidth)
        tmp[:, sampwidth:] = (tmp[:, sampwidth-1:sampwidth] >> 7) * 255
        data = tmp.view("int32")[:, 0]
    elif sampwidth==4:
        data = np.frombuffer(frames, dtype=np.int32)
    data = data.astype(float)/(2**(8*sampwidth-1)) # Normalize (int to float)
    return data

def float2binary(data, sampwidth):
    #data = (data*(2**(8*sampwidth-1)-1)).reshape(data.size, 1) # Normalize (float to int)
    if sampwidth==1:
        data = data+128
        frames = data.astype(np.uint8).tobytes()
    elif sampwidth==2:
        frames = data.astype(np.int16).tobytes()
    elif sampwidth==3:
        a32 = np.asarray(data, dtype = np.int32)
        a8 = (a32.reshape(a32.shape + (1,)) >> np.array([0, 8, 16])) & 255
        frames = a8.astype(np.uint8).tobytes()
    elif sampwidth==4:
        frames = data.astype(np.int32).tobytes()
    return frames

def write_wave(file_name, data, sampwidth=2, fs=48000):
    file = wave.open(file_name, "wb") # open file
    # setting parameters
    file.setnchannels(1)
    file.setsampwidth(sampwidth)
    file.setframerate(fs)
    frames = float2binary(data, sampwidth) # float to binary
    file.writeframes(frames)
    file.close() # close file

def wavread(filename):
    w = wave.open(filename, 'r')
    fs=w.getframerate() #サンプリング周波数
    nframes=w.getnframes() #フレームの総数
    #print(w.getparams())
    wd = w.readframes(w.getnframes())
    wd=np.frombuffer(wd, dtype= "int16")
    w.close()
    return wd

def problemMaker():
    rnum=np.arange(1,44*MLNUM,1)
    problem=np.array([0]*3000)
    fpname="..\DIYproblems\problem("
    max=0
    for num in range(MFNUM):
        tnum=math.floor(random.random()*len(rnum))
        if rnum[tnum]<=44:
            lang="J"
        else:
            lang="E"
            rnum[tnum]-=44
        filename="..\SampleSound\JKspeech-v_1_0\JKspeech\\"+lang+ str(rnum[tnum]).zfill(2)+".wav"
        #filename="..\problem.wav"
        print(filename)
        wdata=wavread(filename)
        nframes=len(wdata)
        if nframes>max:
            tempframes=len(problem)
            problem=np.resize(problem,nframes)
            for i in range(tempframes,nframes):
                problem[i]=0
            max=nframes
        else:
            wdata=np.resize(wdata,len(problem))
            for i in range(nframes,len(problem)):
                wdata[i]=0

        print(wdata)
        
        fpname=fpname+lang+str(rnum[tnum]).zfill(2)+","
        problem+=wdata
        delnum=0
        tempnum=rnum[tnum]
        for i in range(len(rnum)):
            i-=delnum
            if rnum[i]==tempnum+44 or rnum[i]==tempnum:
                rnum=np.delete(rnum,i,0)
                delnum+=1
            
        #plt.plot(wdata)
        #plt.show()
    plt.plot(problem)
    print(problem)
    plt.show()
    fpname=fpname+").wav"
    write_wave(fpname,problem)



def get_ticks_label_set(all_labels:List, num:int)-> Tuple[List, List]:#ラベルの値を変更
    length = len(all_labels)
    step = length//(num-1)
    pick_positions = np.arange(0, length, step)
    pick_labels = all_labels[::step]
    return pick_positions, pick_labels

def fourier(f):    #FFT
    #figtemp, axestemp = plt.subplots(1,1, figsize=fesize)
    #wavelet_type = 'cmor1.5-1.0'
    #nq_f=fs/2.0
    #freqs = np.linspace(1,nq_f,50)
    ## サンプリング周波数に対する比率を算出
    #freqs_rate = freqs / fs
    ##print(freqs_rate)
    ## スケール：サンプリング周波数＝1:fs(1/dt)としてスケールに換算
    #scales = 1 / freqs_rate
    ## 逆順に入れ替え
    #scales = scales[::-1]
    #cwtmatr, freqs_rate = pywt.cwt(f, scales=scales, wavelet=wavelet_type)
    #t = np.arange(0, nframes, 0.5)
    ##t = np.arange(0, nframes/fs, 0.5)
    #print(t)
    ##print(cwtmatr.shape)
    #x_positions, x_labels = get_ticks_label_set(t, num=10)
    #print(x_positions)
    #for i in range(len(x_labels)):
    #    x_labels[i]=x_labels[i]/fs
    #    x_positions[i]/=2
    #y_positions, y_labels = get_ticks_label_set(freqs[::-1], num=10)
    #tnum=0
    #for i in range(len(y_labels)):
    #    y_labels[i]=tnum
    #    y_positions[i]=tnum
    #    tnum+=5
    #y_positions=y_positions[::-1]
    #print(y_labels)
    #print(y_positions)
    #print(x_labels)
    #print(x_positions)

    #n = 1  # 切り捨て桁数
    #y_labels = [math.floor(d * 10 ** n) / (10 ** n) for d in y_labels]
    ##print(y_labels)

    #n = 2  # 切り捨て桁数
    #x_labels = [math.floor(d * 10 ** n) / (10 ** n) for d in x_labels]

    #axestemp.imshow(np.abs(cwtmatr), aspect='auto')
    #plt.yticks(y_positions,y_labels)
    #plt.xticks(x_positions,x_labels)
    #plt.xlabel("Time[s]")
    #plt.ylabel("Frequency[Hz]")
    ##axestemp.set_ylim(0, max(cwtmatr))
    #plt.show()
    #ax = plt.axes()
    #axins = ax.inset_axes([0.45, 0.4, 0.5, 0.5])
    #axins.imshow(np.abs(cwtmatr), aspect='auto')
    #x1, x2, y1, y2 = 0,5,0,30
    #axins.set_xlim(x1, x2)
    #axins.set_ylim(y1, y2)
    #axins.set_xticklabels('')
    #axins.set_yticklabels('')

    #ax.indicate_inset_zoom(axins)
    #plt.show()
    #window_length = [64, 128]
    #hop_length_rate = [1/4, 1/2]

    #figstft, axesstft = plt.subplots(len(window_length), len(hop_length_rate), figsize=(8, 6))

    #for i, wl in enumerate(window_length):
    #    for j, hl in enumerate(hop_length_rate ):
    #        axesstft[i, j].set_title('window={0}, overlap={1}'.format(wl, int(wl*hl)))
    #        axesstft[i, j].specgram(f,NFFT=wl, Fs=fs, noverlap=int(wl*hl),scale='linear')

    #figstft.tight_layout()
    #plt.show()



    limhz=nframes   #周波数限界を決める
    freq = np.linspace(0, limhz, nframes) # 周波数軸
    # 高速フーリエ変換
    F = np.fft.fft(f)
    freq = np.fft.fftfreq(len(f))
    
    # 振幅スペクトルを計算
    Amp = np.abs(F)
    #for i in range(len(f)):
    #    if f[i]!=foi[i]:
    #        print("false")
    plt.plot(freq, Amp)
    plt.grid()
    #plt.show()
    N=1024
    freqs, times, Sx = signal.spectrogram(f, fs=fs, window='hanning',
                                      nperseg=1024, noverlap=N-100,
                                      detrend=False, scaling='spectrum') # スペクトログラム変数
    #axes[2,row].pcolormesh(times, freqs/1000, 10* np.log10(Sx),shading="auto")
    fig1,axesf=plt.subplots(figsize=fesize)
    axesf.pcolormesh(times, freqs/1000, 10* np.log10(Sx),shading="auto")
    #plt.savefig("..\StudyData\\E01,E02,E03.png")   # スペクトログラムをファイルに保存する
    #axes[2,row].set_ylabel('Frequency[kHz]')        #縦軸設定
    #axes[2,row].set_xlabel('Time[s]')       #横軸決定

#fig, axes = plt.subplots(3,2, figsize=fesize)
#axes[0,0].set_title("Japanese")
#axes[0,1].set_title("English")
#axes[1,0].set_title("Japanese_Fourier")
#axes[1,1].set_title("English_Fourier")
#sum=0
#data=wavread("..\DIYproblems\problem(J03,J37,).wav")
#maxlen=len(data)
#axes[0,0].plot(data)
#fourier(data,axes,1)
#for i in range(len(data)):
#    sum+=data[i]
#print(sum/maxlen)
#data=wavread("..\SampleSound\JKspeech-v_1_0\JKspeech\\J03.wav")
#plt.plot(data)
#sum=0
#for i in range(len(data)):
#    sum+=data[i]
#print(sum/maxlen)
#data=wavread("..\SampleSound\JKspeech-v_1_0\JKspeech\\J37.wav")
#plt.plot(data)
#sum=0
#for i in range(len(data)):
#    sum+=data[i]
#print(sum/maxlen)
#plt.show()
#sys.exit()

#problemMaker()
#sys.exit()
#'''超簡単な正弦波を作る'''
#f = 10 # 周波数f(frequency),単位はHz(サイクル毎秒)
#f_s = 100 # サンプリングレート。1秒あたりの測定数

#t = np.linspace(0, 2, 2 * f_s, endpoint = False)# 時間を0から2秒に指定しサンプリング分割を行う(終点は要素に含まない)
#x = np.sin(f * 2 * np.pi * t) # x=sin(2πf)の波形作成

#worlddata=wavread("..\SampleSound\JKspeech-v_1_0\JKspeech\\J01.wav")
#def _update(frame, x, y):
#    """グラフを更新するための関数"""
#    # 現在のグラフを消去する
#    plt.cla()
#    x.append(frame)
#    y.append(worlddata[frame])
#    ## データを更新 (追加) する
#    #for i in range(48):
#    #    x.append(frame*1000/fs)
#    #for i in range(48):
#    #    y.append(worlddata[frame*48+i])
#    # 折れ線グラフを再描画する
#    plt.plot(x, y)


#def main():

#    # 描画領域
#    fig = plt.figure(figsize=(10, 6))
#    interval=1
#    # 描画するデータ (最初は空っぽ)
#    x = []
#    y = []
#    nframes=len(worlddata)
#    params = {
#        'fig': fig,
#        'func': _update,  # グラフを更新する関数
#        'fargs': (x, y),  # 関数の引数 (フレーム番号を除く)
#        'interval': interval,  # 更新間隔 (ミリ秒)
#        'frames': np.arange(0, nframes, 1),  # フレーム番号を生成するイテレータ
#        #'frames': np.arange(0, nframes//48+(1 if nframes%48 else 0), 1),  # フレーム番号を生成するイテレータ
#        'repeat': False,  # 繰り返さない
#    }
#    print(params)
#    anime = animation.FuncAnimation(**params)

#    # グラフを表示する
#    plt.show()


#if __name__ == '__main__':
#    main()
def algorithm():
    print("algorithm")
    #spectrogramをtの代表値を決定して使う？
    #stftや機械学習などで初期値を評価
    #適当に初期値を決める
    #評価
    #評価が良くなるように音声を変えたり、時間をずらす
    #一致したら終了

def strengthen_Study():
    print("強化学習")
    #強化学習

#sys.exit()
#fig, axes = plt.subplots(3,2, figsize=fesize)
#axes[0,0].set_title("Japanese")
#axes[0,1].set_title("English")
#axes[1,0].set_title("Japanese_Fourier")
#axes[1,1].set_title("English_Fourier")
#fourier(x,axes,1)
#o=0
pdata=np.array([0]*360000)
sourcedata=[[[] for i in range(44)]for j in range(2)]
for num in range(LNUM):
    lang=""
    if num==0:
        lang="J"
    else:
        lang="E"
    #波形を見てみる。
    for filenum in range(0,FNUM):
        fign=plt.figure()
        filename="..\SampleSound\JKspeech-v_1_0\JKspeech\\"+lang+ str(filenum+1).zfill(2)+".wav"
        #print(filename)
        #plcolor=plcolor+str(hex(colorn[filenum]))
        tmpdata=wavread(filename)
        for i in range(len(tmpdata)):
            sourcedata[num][filenum].append(tmpdata[i])
        #print(data[num])
        #data=np.resize(data,360000)
        #for i in range(nframes,360000):
        #    data[i]=0
        #pdata=pdata+data
        #for o in range(1,FNUM):
        #    filename="..\SampleSound\JKspeech-v_1_0\JKspeech\\"+lang+ str(o+1).zfill(2)+".wav"
        #    #plcolor=plcolor+str(hex(colorn[filenum]))
        #    w = wave.open(filename, 'r')
        #    fs=w.getframerate() #サンプリング周波数
        #    kframes=w.getnframes() #フレームの総数
        #    k = w.readframes(w.getnframes())
        #    k=np.frombuffer(k, dtype= "int16")
        #    if kframes>nframes:
        #        print(kframes)
        #        data.reshape(kframes)
        #    data=data+k
        #    w.close()
        #plt.plot(data[num][filenum])
        #plt.show()
        #plt.savefig("..\StudyData\\W_"+""+lang+str(filenum+1).zfill(2)+".png")   #ファイルに保存する
        #axes[0,num].plot(data)
        #fourier(data,axes,num)


#for i in range(2):
#    for j in range(44):
#        plt.plot(data[i][j])
#plt.show()
               
fourier(sourcedata[0][0])
fign=plt.figure()
w = wave.open("..\SampleSound\sample_Q_E01\sample_Q_E01\problem.wav", 'r')
fourier(w)
#w = wave.open("..\SampleSound\sample_Q_J01\sample_Q_J01\problem.wav", 'r')
#fs=w.getframerate() #サンプリング周波数
#nframes=w.getnframes() #フレームの総数
#data = w.readframes(w.getnframes())
#data=np.frombuffer(data, dtype= "int16")
#tempdata=data
#w.close()
#plt.plot(data)
#plt.savefig("..\StudyData\\W_E01,E02,E03.png")   # スペクトログラムをファイルに保存する

##axes[0,1].plot(data)
#fourier(data,axes,1)
#sumdata=np.array([0]*len(data))
#num=1
#axes[0,num].plot(data)
#filename="..\SampleSound\JKspeech-v_1_0\JKspeech\\E01.wav"
#data=wavread(filename)
#tempframes=len(data)
#data=np.resize(data,nframes)
#for i in range(tempframes,nframes):
#    problem[i]=0
##axes[0,num].plot(data)
#sumdata+=data
#filename="..\SampleSound\JKspeech-v_1_0\JKspeech\\E02.wav"
#data=wavread(filename)
#tempframes=len(data)
#data=np.resize(data,nframes)
#for i in range(tempframes,nframes):
#    problem[i]=0
##axes[0,num].plot(data)
#sumdata+=data
#filename="..\SampleSound\JKspeech-v_1_0\JKspeech\\E03.wav"
#data=wavread(filename)
#tempframes=len(data)
#data=np.resize(data,nframes)
#for i in range(tempframes,nframes):
#    problem[i]=0
##axes[0,num].plot(data)
#sumdata+=data
#axes[0,num].plot(sumdata)
#for i in range(len(sumdata)):
#    if sumdata[i]!=tempdata[i]:
#        print("false")
#print(fs)
#print(nframes)
#axes[0,num].plot(pdata[19800:nframes+9800])
#print(len(pdata[0:nframes+0]))
#axes[0,num].plot(np.resize(pdata,nframes))
        
                

plt.show()