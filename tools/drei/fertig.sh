# $1 Ordner $2 Ton $3 Ausgabe
ffmpeg -y -v error -framerate 30 -i $1/%04d.jpg -i $2 -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,format=yuv420p" -c:v libx264 -crf 16 -preset slow -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest $3
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 $3
