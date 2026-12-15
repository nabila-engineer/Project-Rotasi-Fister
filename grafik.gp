# Visualisasi hasil simulasi pintu berpenutup otomatis.
# Jalankan dari folder proyek setelah simulasi.py:  gnuplot grafik.gp

# Grafik utama: ditampilkan selebar 0,78 x textwidth pada naskah IEEEtran.
set terminal pngcairo size 1000,620 enhanced font 'DejaVu Sans,20'
set datafile separator ','
set datafile columnheaders
set grid back lc rgb '#cfd8e3' lw 2
set border 3
set tics nomirror

set style line 1 lc rgb '#116c79' lw 4 pt 7 ps 1.8
set style line 2 lc rgb '#c2541c' lw 4 pt 9 ps 1.8
set style line 3 lc rgb '#3c5a8a' lw 4 pt 5 ps 1.8
set style line 9 lc rgb '#9aa7b8' lw 3 dt 2

# --- Grafik 1: riwayat sudut untuk tiga nilai redaman ----------------------
set output 'grafik/riwayat_sudut.png'
set key right top
set xlabel 'Waktu (s)'
set ylabel 'Sudut buka pintu (derajat)'
set xrange [0:10]
set yrange [-15:95]
set xtics 2
set ytics 15
set arrow from 0,0 to 10,0 nohead ls 9
plot 'data/riwayat_sudut.csv' using 1:2 with lines ls 2 title '15 N m s', \
     '' using 1:3 with lines ls 1 title '30 N m s', \
     '' using 1:4 with lines ls 3 title '45 N m s'
unset arrow

# --- Grafik 2: riwayat kecepatan sudut -------------------------------------
set output 'grafik/riwayat_kecepatan.png'
set key right bottom
set xlabel 'Waktu (s)'
set ylabel 'Kecepatan sudut (rad/s)'
set xrange [0:10]
set yrange [-1.35:0.25]
set xtics 2
set ytics 0.25
set arrow from 0,0 to 10,0 nohead ls 9
plot 'data/riwayat_kecepatan.csv' using 1:2 with lines ls 2 title '15 N m s', \
     '' using 1:3 with lines ls 1 title '30 N m s', \
     '' using 1:4 with lines ls 3 title '45 N m s'
unset arrow

# --- Grafik 3: waktu menutup dan energi benturan terhadap redaman ---------
set output 'grafik/redaman_waktu_energi.png'
set key left top
set xlabel 'Tetapan redaman (N m s/rad)'
set ylabel 'Waktu menutup (s)'
set y2label 'Energi benturan (J)'
set logscale y2
set y2tics
set xrange [10:50]
set yrange [0:10]
set y2range [0.0005:5]
set xtics (15,30,45)
set ytics 2
plot 'data/redaman_Nms.csv' using 1:3 with linespoints ls 1 title 'waktu' axes x1y1, \
     '' using 1:6 with linespoints ls 2 title 'energi' axes x1y2
unset logscale y2
unset y2label
unset y2tics

# --- Grafik 4: waktu menutup terhadap kekakuan pegas ----------------------
# Dua grafik berikut ditampilkan berdampingan selebar 0,49 x textwidth,
# sehingga kanvasnya diperkecil agar ukuran huruf tampilnya sama.
set terminal pngcairo size 640,480 enhanced font 'DejaVu Sans,19'
set output 'grafik/kekakuan_waktu.png'
unset key
set xlabel 'Tetapan pegas penutup (N m/rad)'
set ylabel 'Waktu menutup (s)'
set xrange [12:33]
set yrange [0:8]
set xtics (15,20,30)
set ytics 2
plot 'data/kekakuan_Nm.csv' using 1:3 with linespoints ls 1

# --- Grafik 5: energi benturan terhadap massa daun pintu ------------------
set output 'grafik/massa_energi.png'
set xlabel 'Massa daun pintu (kg)'
set ylabel 'Energi benturan (J)'
set xrange [17:48]
set yrange [0:0.015]
set xtics (20,30,45)
set ytics 0.003
set format y '%.3f'
plot 'data/massa_kg.csv' using 1:6 with linespoints ls 1
set format y '%g'

unset output
