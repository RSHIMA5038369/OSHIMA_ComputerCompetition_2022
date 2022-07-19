import numpy as np
import wave
import matplotlib.pyplot as plt


filename = "..\..\SampleSound\JKspeech-v_1_0\JKspeech\\"
extension = ".wav"
accuracy = 20
width = 5
approximate=[]
lang = ['J','E']
nframes=8000
def wavread(filename):#適当に関数化しました
    w = wave.open(filename, 'r')
    fs=w.getframerate() #サンプリング周波数
    nframes=w.getnframes() #フレームの総数
    print(w.getparams())
    wd = w.readframes(w.getnframes())
    wd=np.frombuffer(wd, dtype= "int16")
    w.close()
    return wd

def main():
    bar = 5
    barcount = 0
    boundary = 6000
    for langindex in lang:
        fig=plt.figure()
        for fnum in range(3):
            data=wavread(filename+langindex+str(fnum+1).zfill(2)+extension)
            data=np.abs(data)
            count = 0
            num = 0
            approximate=[]
            while num < len(data):
                count=count+1
                if data[num] > boundary:
                    num+=accuracy-count
                    approximate.append(1)
                    count=0
                if count > accuracy:
                    count=0
                    approximate.append(0)
                num+=1
            temp=len(approximate)
            approximate=np.resize(approximate,nframes)
            for i in range(temp,nframes):
                approximate[i]=0
            #fig=plt.figure()
            plt.plot(approximate)
    data=wavread("..\..\SampleSound\sample_Q_E01\sample_Q_E01\problem.wav")
    data=np.abs(data)
    count = 0
    num = 0
    approximate=[]
    boundary = 8000
    while num < len(data):
        count=count+1
        if data[num] > boundary:
            num+=accuracy-count
            approximate.append(1)
            count=0
        if count > accuracy:
            count=0
            approximate.append(0)
        num+=1
    temp=len(approximate)
    approximate=np.resize(approximate,nframes)
    for i in range(temp,nframes):
        approximate[i]=0
    fig=plt.figure()
    plt.plot(approximate)
    plt.show()


if __name__ == '__main__':
    main()