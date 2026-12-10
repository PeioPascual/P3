clear; close all;

[x, fm] = audioread('prueba.wav');
N_mostres = round(0.03 * fm);
x_30 = x(46200 : N_mostres + 46200);
t = (0:length(x_30) - 1) * 1000 / fm;

plot(t, x_30);
