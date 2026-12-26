#!/bin/zsh
# cut.sh <folder with <id>.mp3 from Freesound> : cuts and levels the recordings into public/audio
set -eu; I=$1; O=${0:A:h}/../../public/audio
c() { # name id start length peak(dB) extra-filter
  local f="highpass=f=${7:-90}${6:+,$6}" d=$4
  local p=$(ffmpeg -v info -ss $3 -t $d -i $I/$2.mp3 -af "aformat=channel_layouts=mono,$f,volumedetect" -f null - 2>&1 | sed -n 's/.*max_volume: \(.*\) dB/\1/p')
  ffmpeg -y -v error -ss $3 -t $d -i $I/$2.mp3 -af "aformat=channel_layouts=mono,$f,volume=$(( $5 - p ))dB,afade=t=in:d=0.004,afade=t=out:st=$(( d - 0.05 )):d=0.05" -ar 44100 -b:a 112k $O/$1.mp3
}
c compact-shot 851291 44.10 1.66 -7 & c compact-rewind 851291 23.40 3.95 -14 "afade=t=in:d=0.25" & c twin-shot 831762 4.37 0.26 -9 "" 160 & c twin-wind 831762 5.62 1.85 -15 "" 160 &
c rangefinder-shot 170139 6.94 0.30 -7 & c rangefinder-wind 170139 5.36 0.90 -10 & c oneuse-shot 85675 0.27 0.30 -8 & c oneuse-wind 85676 0.15 1.92 -15 &
c flash-charge 119902 1.70 2.60 -30 "afade=t=in:d=0.4,afade=t=out:st=1.6:d=1" 1800 & c handle 516487 12.60 0.40 -16 & c film 851291 13.40 1.60 -15 & wait
ffmpeg -y -v error -i $I/453950.mp3 -filter_complex "[0]aformat=channel_layouts=mono,highpass=f=120,asplit[a][b];[a]atrim=3.30:3.50,asetpts=N/SR/TB,volume=9dB,afade=t=out:st=0.16:d=0.04[x];[b]atrim=3.88:4.40,asetpts=N/SR/TB,volume=-1.5dB,afade=t=out:st=0.45:d=0.07[y];[x][y]concat=n=2:v=0:a=1" -ar 44100 -b:a 112k $O/digital-shot.mp3
# the instant camera: its shutter first, then the motor; the last clack a little softer
ffmpeg -y -v error -i $I/234118.mp3 -i $I/540889.mp3 -filter_complex "[0]aformat=channel_layouts=mono,atrim=15.144:15.294,asetpts=N/SR/TB,highpass=f=160,volume=-4dB,afade=t=in:d=0.003,afade=t=out:st=0.08:d=0.07[x];[1]aformat=channel_layouts=mono,atrim=21.05:22.77,asetpts=N/SR/TB,highpass=f=90,volume=13dB,volume=-4dB:enable='gte(t,1.45)',afade=t=out:st=1.62:d=0.1,adelay=90[y];[x][y]amix=inputs=2:normalize=0,alimiter=limit=0.6:level=0" -ar 44100 -b:a 112k $O/instant-out.mp3
