#pythonでA*風に探索
import numpy as np
#import pydub as pd
import matplotlib.pyplot as plt
from numba import jit
import time
#import IPython as IP
#import sounddevice as sd
from scipy import signal
from scipy import fftpack
from scipy import stats
from sklearn.decomposition import FastICA
import wave
#import pywt
import sys
from typing import List, Tuple
import math
import random
from matplotlib import animation
import csv
import time
import copy
from multiprocessing import Process
import multiprocessing
import os
import threading
sumSx=np.array([0]*2000)
CSVfile="statistics.csv"
FNUM=44#ファイルを読み込む個数(最高44)
LNUM=2  #言語を読み込む個数
MNUM=2
MFNUM=10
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
#https://procon33-practice.kosen.work/

def quicksortstr(comp,big=True):
    if len(comp)==0: 
        return []
    smallerSorted = quicksortstr([c for c in comp[1:] if c <= comp[0]],big)
    biggerSorted = quicksortstr([c for c in comp[1:] if c > comp[0]],big)
    #print(biggerSorted+[x[0]]+smallerSorted)
    if big==True:
        return(biggerSorted+[comp[0]]+smallerSorted)
    else:
        return(smallerSorted+[comp[0]]+biggerSorted)

def problemMaker():     #問題の作り方の修正
    rnum=np.arange(1,44*MLNUM,1)
    problem=np.array([0]*3000)
    fpname="..\DIYproblems\problem("
    max=float('inf')
    fpstr=[];
    for num in range(MFNUM):
        tnum=math.floor(random.random()*len(rnum))
        if rnum[tnum]<=44:
            lang="J"
        else:
            lang="E"
            rnum[tnum]-=44
        filename="..\SampleSound\JKspeech-v_1_0\JKspeech\\"+lang+ str(rnum[tnum]).zfill(2)+".wav"
        fpstr.append(lang+str(rnum[tnum]).zfill(2));
        #filename="..\problem.wav"
        print(filename)
        wdata=wavread(filename)
        nframes=len(wdata)
        if nframes<max:
            problem=np.resize(problem,nframes)
            max=nframes
        else:
            wdata=np.resize(wdata,max)

        print(wdata)
        
        #fpname=fpname+lang+str(rnum[tnum]).zfill(2)+","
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
    fpstr=quicksortstr(fpstr,False)
    for s in fpstr:
        print(s)
        fpname=fpname+s+","
    #sys.exit()
    fpname=fpname+").wav"
    write_wave(fpname,problem)



def get_ticks_label_set(all_labels:List, num:int)-> Tuple[List, List]:#ラベルの値を変更
    length = len(all_labels)
    step = length//(num-1)
    pick_positions = np.arange(0, length, step)
    pick_labels = all_labels[::step]
    return pick_positions, pick_labels

def normalize(sx):
    max=0
    for i in range(len(sx)):
        for j in range(len(sx[i])):
            if max<sx[i][j]:
                max=sx[i][j]
        for j in range(len(sx[i])):
            sx[i][j]=sx[i][j]/max
    return sx

def calc_grad(checks):
    grad=[[0]for i in range(len(checks))]
    for i in range(len(checks)):
        for j in range(len(checks[i])-1):
            grad[i].append(checks[i][j+1]-checks[i][j])
    gradn=[[]for i in range(len(checks))]
    for i in range(len(grad)):
        for j in range(len(grad[i])-1):
            if grad[i][j]>=0 and grad[i][j+1]<0:
                gradn[i].append(j)
    return gradn

def grad_nsort(checks,n=2):
    grad=[[0]for i in range(len(checks))]
    for i in range(len(checks)):
        for j in range(len(checks[i])-1):
            grad[i].append(checks[i][j+1]-checks[i][j])
    gradn=[[]for i in range(len(checks))]
    for i in range(len(grad)):
        for j in range(len(grad[i])-1):
            if grad[i][j]>=0 and grad[i][j+1]<0:
                gradn[i].append(j)
    gradnsort=[[]for i in range(len(checks))]
    
    for i in range(len(gradn)):
        if n<0:
            n=len(gradn[i])
        for t in range(n):
            max=0
            flag=False
            for j in gradn[i]:
                if j not in gradnsort[i]:
                    flag=True
                    max=j
                    break
            if flag==False:
                break
            for j in gradn[i]:
                if checks[i][j]>checks[i][max] and j not in gradnsort[i]:
                    max=j
            gradnsort[i].append(max)
    return gradnsort

def quicksort(x,comp,big=True):
    if len(comp)==0: 
        return []

    smallerSorted = quicksort([x[a] for a in range(1,len(x)) if comp[a] <= comp[0]],[c for c in comp[1:] if c <= comp[0]],big)
    biggerSorted = quicksort([x[a] for a in range(1,len(x)) if comp[a] > comp[0]],[c for c in comp[1:] if c > comp[0]],big)
    #print(biggerSorted+[x[0]]+smallerSorted)
    if big==True:
        return(biggerSorted+[x[0]]+smallerSorted)
    else:
        return(smallerSorted+[x[0]]+biggerSorted)

max_data_num={}
psorts=[]
pSx=[]
sorts=[[[] for i in range(44)]for j in range(2)]
Sxs=[[]for j in range(2)]
count=0

def write_spectrogram(count,Sx):
    if count<FNUM:
        lang="J"
    elif count<FNUM*LNUM:
        count-=FNUM
        lang="E"
    else:
        count=1
        lang="P"
    f=0
    while True:
        try:
            file=open("Spectrograms\\"+lang+str(count)+"_"+str(f)+".txt")
        except OSError as e:
            break
        file.close()
        os.remove("Spectrograms\\"+lang+str(count)+"_"+str(f)+".txt")
        f+=1
    for k in range(len(Sx)):
        file=open("Spectrograms\\"+lang+str(count)+"_"+str(k)+".txt","w",encoding="utf-8")
        #print(Sx[k])
        for tag in range(len(Sx[k])):
            file.write(str(float(Sx[k][tag]))+"\n")
        file.close()

def read_spectrogram(count):
    if count<FNUM:
        lang="J"
    elif count<FNUM*LNUM:
        count-=FNUM
        lang="E"
    else:
        count=1
        lang="P"
    k=0
    Sx=[]
    while True:
        try:
            file=open("Spectrograms\\"+lang+str(count)+"_"+str(k)+".txt")
        except OSError as e:
            break
        lines= file.readlines()
        for f in range(len(lines)):
            lines[f]=float(lines[f])
        #for f in range(len(lines)):
        #Sxs[count//FNUM][k].append(float(lines[f]))
        Sx.append(lines)
        k+=1
        file.close()
    return Sx




def fourier(f,is_write):    #FFT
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
    #print(cwtmatr)
    #sys.exit()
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
    #limhz=nframes   #周波数限界を決める
    #freq = np.linspace(0, limhz, nframes) # 周波数軸
    # 高速フーリエ変換
    #F = np.fft.fft(f)
    #freq = np.fft.fftfreq(len(f))
    
    # 振幅スペクトルを計算
    #Amp = np.abs(F)
    #for i in range(len(f)):
    #    if f[i]!=foi[i]:
    #        print("false")
    #plt.plot(freq, Amp)
    #plt.grid()
    #plt.show()

    global count
    if is_write==True:
        f=np.array(f)
        N=1<<14 #2のx乗
        freqs, times, Sx = signal.spectrogram(f, fs=fs, window='hann',
                                          nperseg=N, noverlap=N//2,
                                          detrend=False, scaling='spectrum') # スペクトログラム変数
        Sx=Sx.T 
        write_spectrogram(count,Sx)
    else:
        Sx=read_spectrogram(count)
    grad=grad_nsort(Sx,9)
    #print()
    #print(len(grad[0]))
    #print()
    #plt.plot(Sx[0])
    #plt.show()
    #Sx=normalize(Sx)
    #max=0
    #for i in range(len(Sx[0])):
    #    print(str(i)+":"+str(Sx[0][i]))    ##2番目との差をソートして見つけていく?
    #    if Sx[0][max]<Sx[0][i]:
    #        max=i
    #print(Sx[0][max])
    #print(max)
    #fig=plt.figure()
    #plt.plot(Sx[0])
    #plt.show()
    #sys.exit()
    global max_data_num
    
    global sorts
    global psorts
    global Sxs
    global pSx
    
    if count//FNUM>=LNUM:
        pSx.append(Sx)
        psorts.append(grad)
    else:
        Sxs[count//FNUM].append(Sx)
        sorts[count//FNUM][count%FNUM].append(grad)
    #print(sorts[count//FNUM][count%FNUM][0][0][0])
    #plt.plot(Sxs[count//FNUM][count%FNUM][1])
    #tfig=plt.figure()
    #plt.plot(Sx[1])
    #plt.show()
    #for i in range(len(Sx)):
        #if i==15and count==0:
        #plt.plot(Sx[i])
        #plt.show()
        #if count//FNUM >= LNUM:
        #    psorts.append(quicksort(range(len(Sx[i])),Sx[i]))
        #else:
        #    sorts[count//FNUM][count%FNUM].append(quicksort(range(len(Sx[i])),Sx[i]))
        #max_data=0
        
        #print(sorts[count//FNUM][count][len(sorts[count//FNUM][count])-1])
        #plt.plot(Sx[i][sorts[count//FNUM][count][len(sorts[count//FNUM][count])-1]])
        #plt.plot(sorts[count//FNUM][count][len(sorts[count//FNUM][count])-1])
        #for j in range(len(Sx[i])):
            
            
        #    if Sx[i][max_data]<Sx[i][j]:
        #        max_data=j
        ##plt.show()
        #if max_data not in max_data_num:
        #    max_data_num[max_data]=0
        #max_data_num[max_data]+=1
    print(count)
    count+=1
    #print(max_data_num)
    #print(freqs)
    #fig=plt.figure()
    #plt.plot(Sx[0])
    #fig2=plt.figure()
    #global sumSx
    #if len(sumSx)<len(Sx[0]):
    #    sumSx=np.resize(sumSx,len(Sx[0]))
    #for i in range(len(Sx[0])):
    #    sumSx[i]+=Sx[0][i]
    #plt.plot(sumSx)
    #print(len(Sx[1]))#513#2685 100個で1秒?#2285
    #axes[2,row].pcolormesh(times, freqs/1000, 10* np.log10(Sx),shading="auto")
    
    #fig1,axesf=plt.subplots(figsize=fesize)
    #axesf.pcolormesh(times, freqs/1000, 10* np.log10(Sx),shading="auto")
    #plt.show()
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

class Node:
    #@jit
    def __init__(self,state,psorts,divide_num,select,tag=1,cost=0):
        '''コンストラクタ'''
        self.state=state#copy.deepcopy(state)
        self.psorts=psorts#copy.deepcopy(psorts)
        self.cost=cost
        self.tag=tag
        self.divide_num=divide_num
        self.select=select
    #@jit
    def sort_select(self,check):
        '''選択した札を小さい順にソート'''
        check_list=copy.deepcopy(self.select)
        for snum in range(1,len(self.select)):
            if check<self.select[snum]:
                check_list.insert(snum,check)
                return check_list
        check_list.append(check)
        return check_list

    #@jit
    def multi_calc_node_info(self,i,t,Sxs,next_node,min,sorts,check_combo):#どんどん変数化して高速化？
        '''並列計算で追加するかどうかを確認する'''
        t1=time.time()
        print("start:"+str(i)+"-"+str(t))
        for j in range(len(Sxs[i][t])):
            t2=time.time()
            if len(sorts[i][t][0])+1<=j-self.tag+len(self.psorts):
                break
            tmps=""
            for s in self.sort_select(str(i)+str(t).zfill(2)+":"+str(j)):
                if s=="-1":
                    continue
                tmps+=s
            if tmps in check_combo:
                continue
            flag=True
            for tag in range(len(self.state[0])):
                if j-self.tag+tag<0:
                    flag=False
                    break
                elif len(sorts[i][t][0])<=j-self.tag+tag or len(self.psorts)<=tag:
                    flag=False
                    break
                #mountnum=len(sorts[i][t][0][j-self.tag+tag])
                mountnum=len(self.psorts[tag])
                dif=0
                for k in range(len(sorts[i][t][0][j-self.tag+tag])): #各山の場所と比較#2分探索で高速化
                    upper=mountnum-1
                    lower=0
                    aim=sorts[i][t][0][j-self.tag+tag][k]
                    while lower<=upper:
                        #print("----------------------------------------")
                        #print("lower:"+str(lower))
                        #print("upper:"+str(upper))
                        #print("aim:"+str(aim))
                        middle=(upper+lower)//2
                        #print("middlenum:"+str(self.psorts[tag][middle]))
                        #print("----------------------------------------")
                        if self.psorts[tag][middle]==aim:
                            break
                        elif self.psorts[tag][middle]<=aim:
                           lower=middle+1
                        else:
                           upper=middle-1
                    if lower<=upper:
                        dif=0
                    elif upper<0:
                        dif=dif+(abs(self.psorts[tag][0]-aim))
                    elif lower==mountnum:
                        dif=dif+(abs(self.psorts[tag][mountnum-1]-aim))
                    else:
                        if abs(self.psorts[tag][upper]-aim)>=abs(self.psorts[tag][lower]-aim):
                            dif=dif+(abs(self.psorts[tag][lower]-aim))
                        else:
                            dif=dif+(abs(self.psorts[tag][upper]-aim))
                    #print(dif)    
                    #evol_min=1000000
                    #for aim in self.psorts[tag]:
                        
                    #    if abs(sorts[i][t][0][j-self.tag+tag][k]-aim)<evol_min:
                    #        evol_min=abs(sorts[i][t][0][j-self.tag+tag][k]-aim)
                    #dif+=evol_min
                    #print(dif)
                    
                    if dif>min*len(sorts[i][t][0][j-self.tag+tag]):
                    #if dif>min+3:
                        flag=False
                        break
                    #dif=0
                #print(dif)
                if flag==False:
                    break

            if flag==True:   #すべての山の場所がmin以下だった場合
                #print("True")
                state=self.calc_state(i,t,j,Sxs)
                #minus=0
                #for check in range (len(self.state[0])):
                #    #plt.plot(state[0][check])
                #    #plt.show()
                #    for x in range(len(self.state[0][check])):
                #        if state[0][check][x]<-10000:
                #            #print(self.select)
                #            #print(str(check)+" "+str(x))
                #            #plt.plot(self.state[0][check])
                #            #plt.show()

                #            minus+=1
                #if minus>=len(self.state[0])*10:
                #    print("対象外")    
                #    continue

                print((i,t,j))
                t3=time.time()
                print("t2:"+str(time.time()-t2))
                next_node.put(Node(state,self.psorts,self.divide_num-1,self.sort_select(str(i)+str(t).zfill(2)+":"+str(j)),self.tag,self.calc_evaluation(state)))
                print("t3:"+str(time.time()-t3))
        print("end:"+str(i)+"-"+str(t)+".time:"+str(time.time()-t1))

    #@jit
    def appendnode(self,min,check_combo):   #一回あたり最低でも30秒以内にしたい#threadingからmultiprocessingにしたいthreadingは変わらないらしい
        '''ノードを追加する'''
        
        next_node=multiprocessing.Queue()   #並列処理用のキュー
        #next_node=[]
        #p=multiprocessing.Pool(10)
        p=[]    #マルチプロセス管理用リスト
        d_node=[]   #このノードでの札の候補
        n_num=0
        #print(self.select)
        for i in range(LNUM):
            for t in range(FNUM):
                skip=False
                for s in self.select: #すでに選んだ札を除外
                    #print(s[:3])
                    if s[1:3]==str(t).zfill(2):
                        skip=True
                        break
                if skip==True:
                    continue
                #print(os.cpu_count())
                #p.append(Process(target=self.multi_calc_node_info,args=(i,t,Sxs,next_node,min,sorts,check_combo,)))
                p.append(threading.Thread(target=self.multi_calc_node_info,args=(i,t,Sxs,next_node,min,sorts,check_combo,)))
                p[len(p)-1].start()
                #self.calc_node_info(i,t,Sxs,next_node,min,sorts,check_combo)

                if len(p)>=1:  #ここを並列化したらもっと早くなるかも
                    while True:
                        alive_flag=True
                        while not next_node.empty():
                            #print("num:"+str(next_node.qsize()))
                            d_node.append(next_node.get(True))
                        delnum=0
                        for k in range(len(p)):
                            k-=delnum
                            if not p[k].is_alive():
                                #ここらへんで整理して消去
                                if len(d_node)>1000:
                                    d_node=sort_node(d_node)
                                    del d_node[100:]
                                p[k].join()
                                #os.system('taskkill /F /PID ' + str(p[k].pid))
                                del p[k]
                                delnum+=1
                                alive_flag=False
                        if alive_flag==False:
                            break
                if len(d_node)-n_num>LNUM*FNUM:
                    n_num=len(d_node)
                    min-=0.05
        
        while True:
            while not next_node.empty():
                #print("num:"+str(next_node.qsize()))
                d_node.append(next_node.get())
            
            delnum=0
            for k in range(len(p)):
                k-=delnum
                if not p[k].is_alive():
                    p[k].join()
                    #os.system('taskkill /F /PID ' + str(p[k].pid))
                    del p[k]
                    delnum+=1
                    

            if len(p)==0 and next_node.empty():
                break
            if next_node.empty():
                continue
                #break
        p.clear()
        return d_node
        #return next_node

    
    #@jit
    def calc_evaluation(self,state):
        '''盤面の評価'''
        tm=0
        mcount=0
        for tag in range(len(state[0])):
            for x in range(0,len(state[0][tag]),1):
                tm+=abs(state[0][tag][x])
                if state[0][tag][x]<0:
                    mcount+=2
        tm+=mcount
        return tm
    #@jit
    def calc_state(self,i,t,j,Sxs): #並列処理で高速化
        '''盤面の計算'''
        state=copy.deepcopy(self.state)
        for tag in range(len(self.state[0])):
        #for tag in range(2):
            if j-self.tag+tag<0:
                continue
            elif j-self.tag+tag>=len(Sxs[i][t]):
                break
            for x in range(len(self.state[0][tag])):
                if x>len(Sxs[i][t][j-self.tag+tag]):
                    break
                sub=self.state[0][tag][x]-Sxs[i][t][j-self.tag+tag][x]
                state[0][tag][x]=sub
                #if sub<0:
                #    state[0][tag][x]=0
                #else:
                #    state[0][tag][x]=sub
        return state
#@jit
def find_node_min_number(node):
    '''評価が一番いいノードを選択'''
    if len(node)==0:
        return
    min=0
    for i in range(len(node)):
        if node[min].cost>node[i].cost:
            min=i
    return min
#@jit
def sort_node(comp):
    '''ノードを小さい順にソート'''
    if len(comp)==0: 
        return []

    smallerSorted = sort_node([c for c in comp[1:] if c.cost <= comp[0].cost])
    biggerSorted = sort_node([c for c in comp[1:] if c.cost > comp[0].cost])

    return(smallerSorted+[comp[0]]+biggerSorted)
#@jit
def algorithm(divide_num):
    '''A*風'''
    divide_num=10
    #sys.setrecursionlimit(2000)
    canditate_num=3
    min=1.6      #ここの調整次第でどうなるか
    print("algorithm")

                    

    #dp=[]
    #for tag in range(len(pSx[0])):
    #    for i in range(len(pSx[0][tag])):
    #        dp.append(pSx[0][tag][i])
    #plt.plot(dp,color="green")
    ##dp.clear()
    #dpi=0
    #for t in range(3):
    #    dpi=0
    #    for tag in range(len(Sxs[0][t])):
    #        for i in range(len(Sxs[0][t][tag])):
    #            #dp.append(Sxs[0][t][tag][i])
    #            if len(dp)==dpi:
    #                break
    #            dp[dpi]-=Sxs[0][t][tag][i]
    #            dpi+=1
    #    #plt.plot(dp)
    #    #dp.clear()
    #plt.plot(dp)
    #dp.clear()
    #for t in range(3):
    #    for tag in range(len(Sxs[0][t])):
    #        for i in range(len(Sxs[0][t][tag])):
    #            dp.append(Sxs[0][t][tag][i])
    #    plt.plot(dp)
    #    dp.clear()
    #plt.show()
    #plt.plot(pSx[0][0])
    #plt.show()

    check_combination={}    #組み合わせ確認用リスト
    node=Node(pSx,psorts[0],divide_num,[str(-1)])   #初期ノードの生成
    openlist=node.appendnode(min,check_combination) #ありそうな札を探索して追加

    #for q in openlist:
    #    s=""
    #    for i in range(1,len(q.select)):
    #        s+=q.select[i]
    #    if s not in check_combination:
    #        check_combination[s]=0
    #    check_combination[s]+=1

    selectlist=[]
    #print(check_combination)
    #input()
    print(len(openlist))
    #print(openlist[0].select)
    while len(openlist)!=0:
        p=find_node_min_number(openlist)
        print(len(openlist))
        print(openlist[p].select)
        #closedlist.append=openlist[p]
        tmplist=openlist[p].appendnode(min,check_combination)
        if len(tmplist)==0:
            min+=0.1
        elif len(tmplist)>=LNUM*FNUM:
            min-=0.01
        for q in tmplist:
            s=""
            for i in range(1,len(q.select)):
                s+=q.select[i]
            if s not in check_combination:
                check_combination[s]=0
            check_combination[s]+=1
        if len(openlist)>10000:
            openlist=sort_node(openlist)
            del openlist[1000:]
        #print(check_combination)
        #input()
        if len(tmplist)!=0:
            for tmp in tmplist:
                openlist.append(tmp)
        
        del openlist[p]
        if len(openlist)==0:
                break
        while openlist[find_node_min_number(openlist)].divide_num==0:
            p=find_node_min_number(openlist)
            print(openlist[p].select)
            selectlist.append(openlist[p])
            del openlist[p]
            if len(openlist)==0 or len(selectlist)==canditate_num:
                break
        if len(selectlist)==canditate_num:
            break
    print(len(selectlist))
    selectlist=sort_node(selectlist)
    for i in range(len(selectlist)):
        print(selectlist[i].select)
    sys.exit()

    #累乗和で短縮
    #spectrogramをtの代表値を決定して使う？
    #stftや機械学習などで初期値を評価
    #適当に初期値を決める
    #評価
    #評価が良くなるように音声を変えたり、時間をずらす
    #一致したら終了
#@jit
def main():
    #problemMaker()
    #sys.exit()
    global count
    tag=1
    #pdata=np.array([0]*360000)
    #sourcedata=[[[] for i in range(44)]for j in range(2)]
    #for num in range(LNUM):
    #    #lang=""
    #    #if num==0:
    #    #    lang="J"
    #    #else:
    #    #    lang="E"
    #    for filenum in range(0,FNUM):
    #        fourier(1,False)
    #        #fourier(tmpdata)
    count=FNUM*LNUM
    pfilename="..\SampleSound\sample_Q_J01\sample_Q_J01\problem.wav"
    #pfilename="..\DIYproblems\problem(E04,E05,E18,E19,E26,E33,J01,J02,J10,J11,J13,J20,J30,J32,J43,).wav"
    problemdata=wavread(pfilename)
    fourier(problemdata,True)
    sys.exit();
    #sss=pSx
    #plt.plot(sss[0][1])
    #plt.plot(Sxs[0][0][1])
    #plt.plot(Sxs[0][1][1])
    #plt.plot(Sxs[0][2][1])
    #plt.show()
    #for i in range(len(pSx[0])):
    #    for x in range(len(sss[0][i])):
    #        sss[0][i][x]=abs(sss[0][i][x]-Sxs[0][0][i][x])
    #        #if sss[0][i][x]-Sxs[0][0][i][x]>=0:
    #        #    sss[0][i][x]-=Sxs[0][0][i][x]
    #        #else:
    #        #    sss[0][i][x]=0
    #for i in range(len(pSx[0])):
    #    for x in range(len(sss[0][i])):
    #        sss[0][i][x]=abs(sss[0][i][x]-Sxs[0][1][i][x])
    #        #if sss[0][i][x]-Sxs[0][1][i][x]>=0:
    #        #    sss[0][i][x]-=Sxs[0][1][i][x]
    #        #else:
    #        #    sss[0][i][x]=0
    #plt.plot(sss[0][1])
    #plt.plot(Sxs[0][2][1])
    #plt.show()
    #global pSx
    #for i in range(len(pSx)):
    #    for j in range(len(pSx[i])):
    #        pSx[i][j]*=1.1
    psorts.clear()
    psorts.append(calc_grad(pSx[0]))
    print(psorts[0][0])
    #print(len(psorts))
    #input()

    #pmax=0
    #for i in range(len(psorts[0])):
    #    if pmax<len(psorts[0][i]):
    #        pmax=len(psorts[0][i])
    #tag=pmax
    #print("pmax"+str(tag))

    #print(psorts[0][tag])
    #plt.plot(pSx[0][tag])
    #plt.show()
    #print(sorted(max_data_num.items()))
    
    #plt.plot(pSx[0][1])
    #plt.plot(Sxs[0][0][0])
    #plt.plot(Sxs[0][1][0])
    #plt.plot(Sxs[0][2][0])
    #sys.exit()
    #plt.show()
    checklist=[]#[[[] for i in range(44)]for j in range(2)]
    #sys.exit()
    #plt.plot(pSx[0][tag])
    #plt.show()
    min=100
    divide_num=3
    repeat_num=divide_num
    select={}
    algorithm(divide_num)
    #plt.plot(pSx[0][tag])
    #plt.plot(Sxs[0][1][1])
    #plt.plot(Sxs[0][2][1])
    #plt.show()
    while divide_num>0:
        print(psorts[0][tag])
        print(sorts[0][0][0][tag])
        print()
        
        #for num in range(divide_num):
        #for count in range(len(pSx)):
        for i in range(LNUM):
            for t in range(FNUM):
                if str(i)+str(t) in select:
                    continue
                for j in range(len(Sxs[i][t])):
                    #print("s:"+str(sorts[i][t][0][j]))
                    #time.sleep(0)
                    #c=0
                    dif=0
                    for k in range(len(sorts[i][t][0][j])):
                        evol_min=1000000
                        for aim in psorts[0][tag]:
                            if abs(sorts[i][t][0][j][k]-aim)<evol_min:
                                evol_min=abs(sorts[i][t][0][j][k]-aim)
                        dif+=evol_min
                        #if sorts[i][t][0][j][k] not in psorts[0][tag]:
                        #    dif=1
                        #    print(c)
                        #    dif+=1
                    #dif=c  
                    #dif=psorts[0][tag][0]-sorts[i][t][0][j][0]
                    #sa=psorts[0][tag][1]-sorts[i][t][0][j][0]
                    if abs(dif)<=min:
                        #print()
                        #print(str(i)+":"+str(t)+":"+str(j))
                        #print(psorts[0][tag])
                        #print(sorts[i][t][0][j])
                        #input()
                        tm=0
                        #checklist.append([i,t,j,dif])
                        #continue
                        dif=0
                        for x in range(len(pSx[0][tag])):
                            if x+dif<0:
                                continue
                            elif x+dif>=len(pSx[0][tag]) or x+dif>=len(Sxs[i][t][j]):
                                break
                            if abs(Sxs[i][t][j][x]-pSx[0][tag][x+dif])<=pSx[0][tag][x+dif]/divide_num:
                                tm+=abs(Sxs[i][t][j][x]-pSx[0][tag][x+dif])
                            else:
                                tm+=1.2*abs(Sxs[i][t][j][x]-pSx[0][tag][x+dif])
                            #if Sxs[i][t][j][sorts[i][t][0][j][0]]<pSx[0][tag][psorts[0][tag][0]]/divide_num: #or Sxs[i][t][j][sorts[i][t][0][j][1]]<pSx[0][tag][psorts[0][tag][1]]/divide_num:
                            #    tm+=1
                        #print("a")
                        #plt.plot(pSx[0][1])
                        #plt.plot(Sxs[i][t][j])
                        #plt.show()
                        #if tm<=100:
                        checklist.append([i,t,j,tm])
        #tag+=1
        #for i in range(len(checklist)):
        #    for j in range(checklist[i][2],checklist[i][2]+1):
        #        print("s2:"+str(sorts[checklist[i][0]][checklist[i][1]][0][j]))
        #        time.sleep(0)
        #        dif=psorts[0][tag][0]-sorts[checklist[i][0]][checklist[i][1]][0][j][0]
        #        #if abs(dif)<min:
        #        #print("aaaaa")
        #        tm=0
        #        for x in range(len(pSx[0][tag])):
        #            if x+dif<0:
        #                continue
        #            elif x+dif>=len(pSx[0][tag]) or x+dif>=len(Sxs[checklist[i][0]][checklist[i][1]][j]):
        #                break
        #            if Sxs[checklist[i][0]][checklist[i][1]][j][x]>pSx[0][tag][x+dif] or Sxs[checklist[i][0]][checklist[i][1]][j][sorts[checklist[i][0]][checklist[i][1]][0][j][0]]<pSx[0][tag][psorts[0][tag][0]]/divide_num:
        #                tm+=1
        #        checklist.append([checklist[i][0],checklist[i][1]],j,tm)
        cnsort=quicksort(range(len(checklist)),[checklist[i][3] for i in range(len(checklist))],False)
        #tag+=1
        del cnsort[10:]
        print([checklist[cnsort[i]] for i in range(len(cnsort))])
        print("^evol")
        input()
        #print(checklist)
        tm=0
        for i in range(len(checklist)):
            if checklist[i][3]<checklist[tm][3]:
                tm=i
        for i in range(len(checklist)):
            if checklist[i][3]==checklist[tm][3]:
                print(checklist[i])

        #fig1=plt.figure()
    
        #plt.plot(Sxs[0][0][0][0:len(pSx)]+Sxs[0][0][1][0:len(pSx)]+Sxs[0][0][1][0:len(pSx)])
        #fig2=plt.figure()
        #plt.plot(Sxs[0][0][0])
        #plt.plot(Sxs[0][0][1])
        #plt.plot(Sxs[0][0][2])
        plt.plot(Sxs[checklist[tm][0]][checklist[tm][1]][checklist[tm][2]])
        display_pSx=[]
        #print("display:"+str(len(display_pSx)))
        #dif=psorts[0][1][0]-sorts[0][0][0][1][0]
        #dif=psorts[0][1][0]-sorts[checklist[tm][0]][checklist[tm][1]][0][checklist[tm][2]][0]
        dif=0
        #print(dif)
        for x in range(len(pSx[0][1])):
            if x+dif<0:
                display_pSx.append(0)
            elif x+dif>=len(pSx[0][1]):
                break
            else:
                display_pSx.append(pSx[0][1][x+dif])
        plt.plot(display_pSx)
        plt.show()
        checkdic={}
        for i in range(len(checklist)):
            if checklist[i][1] not in checkdic:
                checkdic[checklist[i][1]]=0
            checkdic[checklist[i][1]]+=1
        print(checkdic)
        if divide_num<0:
            break
        print()
        print(psorts[0][1])
        print(sorts[0][1][0][1])
        #plt.plot(calc_grad(pSx[0])[1])
        #plt.show()
        select[str(checklist[tm][0])+str(checklist[tm][1])]=checklist[tm][2]
        #plt.plot(pSx[0][tag])
        #plt.plot(Sxs[0][1][1])
        #plt.show()
        divide_num-=1
        for i in range(len(pSx[0][tag])):
            ptmp=pSx[0][tag][i]-Sxs[checklist[tm][0]][checklist[tm][1]][checklist[tm][2]][i]
            if ptmp<0:
                pSx[0][tag][i]=0
            else:
                pSx[0][tag][i]=ptmp
        psorts.clear()
        psorts.append(grad_nsort(pSx[0],-1))
        plt.plot(pSx[0][tag])
        plt.show()
        
        
        print("select:"+str(checklist[tm]))
        
            
        time.sleep(3)
        checklist.clear()
        
    print("select:"+str(select))
    

    #plt.show()
    #sys.exit()
    
    
    ###要素数え上げ###
    #keynum
    #for i in range(2):
    #    for j in range(44):
    #        for t in sourcedata[i][j]:
    #            if str(t) not in keynum:
    #                keynum[str(t)]=0
    #            keynum[str(t)]+=1
    #list_key=list()
    #for s in keynum:
    #    list_key.append([s,keynum[s]])

    ##for s in keynum:
    ##    print(s+":"+str(keynum[s]))
    #f = open(CSVfile, mode="w",newline="")
    #writer = csv.writer(f,delimiter=",")
    #writer.writerows(list_key)
    #f.close()
    #sys.exit() 
  
    ###累乗和###     
    #sumdata=[[[] for i in range(44)]for j in range(2)]      
    #for i in range(2):
    #    for j in range(44):
    #        sumdata[i][j].append(0)
    #        for d in sourcedata[i][j]:
    #            sumdata[i][j].append(sumdata[i][j][len(sumdata[i][j])-1]+d)
    #r,l=10,0
    #print(sumdata[0][0][r]-sumdata[0][0][l])
    #sumd=0
    #for i in range(10):
    #    sumd+=sourcedata[0][0][i]
    #print("sumd:"+str(sumd))

if __name__ == '__main__':
    main()


def strengthen_Study():
    print("強化学習")
    #強化学習


        
                

plt.show()
