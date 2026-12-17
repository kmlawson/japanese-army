// Place name -> [longitude, latitude], approximate (to about 0.1 degree). Regions get a point near the middle of the
// area the troops held. Longest name found in a stay's place text wins; "A → B" is read as a route.
const G=`
Tokyo 139.75 35.68;Himeji 134.69 34.82;Hirosaki 140.47 40.6;Kanazawa 136.65 36.56;Sendai 140.87 38.26;Kumamoto 130.7 32.8;Utsunomiya 139.88 36.55;Kyoto 135.77 35.0;Osaka 135.52 34.68
Zentsuji 133.78 34.22;Kurume 130.51 33.32;Nagoya 136.9 35.18;Hiroshima 132.46 34.4;Asahikawa 142.37 43.77;Kochi 133.53 33.56;Kobayashi 130.97 31.99;Wakkanai 141.67 45.41;Obihiro 143.2 42.92;Kushiro 144.38 42.98;Fukushima 140.47 37.76
Yūfutsu 141.75 42.65;Kajiki 130.66 31.73;Satsuma-Sendai 130.3 31.81;Odawara 139.15 35.26;Numazu 138.86 35.1;Miyakonojō 131.06 31.72;Shibushi 131.1 31.47;Gotemba 138.93 35.31;northern Chiba 140.4 35.8;eastern Chiba 140.4 35.6;Naruto 140.41 35.6
Fukuyama 133.36 34.49;Sano and Tochigi 139.6 36.35;Narashino 140.05 35.7;Fukuoka 130.4 33.59;Kyushu 130.8 32.6;Shikoku 133.5 33.7;Hokkaido 142.5 43.3;Toyohara 142.74 46.96;Takada 138.25 37.11;Toyohashi 137.39 34.77;Okayama 133.93 34.65;Hiratsuka 139.35 35.33
Seoul 126.98 37.55;Korea 127.6 36.6;Yongsan 126.97 37.53;Ranam 129.69 41.75;Pyongyang 125.75 39.03;Hamhung 127.54 39.92;Daegu 128.6 35.87;Jeju 126.55 33.4
Taiwan 120.9 23.9;Taipei 121.53 25.05;Keelung 121.74 25.13;Hsinchu 120.97 24.8;Chiayi 120.45 23.48;Kaohsiung 120.3 22.63;Pingtung 120.49 22.67;Southern Taiwan 120.4 22.9;South of Kaohsiung 120.4 22.5;Okinawa 127.75 26.25;Southern Okinawa 127.7 26.15;Shuri 127.72 26.22;Ozato 127.73 26.16;Miyako-jima 125.3 24.8
Manchuria 125.3 43.9;Eastern Manchuria 130.5 45.3;Western Manchuria 121.5 47.5;Northern Manchuria 127.5 49.5;Linkou 130.27 45.28;Sunwu 127.33 49.42;Jiamusi 130.37 46.81;Hunchun 130.36 42.86;Jinzhou 121.13 41.1;Dalian 121.6 38.92;Arxan 119.94 47.18;Inder 122.9 46.72
Mishan 131.87 45.53;Gongzhuling 124.82 43.5;Taonan 122.78 45.33;Dongning 131.12 44.07;Qiqihar 123.96 47.35;Handagai 119.4 47.5;Hailar 119.75 49.21;Nomonhan 118.38 47.9;Khalkhin Gol 118.6 47.7;Harbin 126.63 45.75;Changchun 125.32 43.88;Liaoyang 123.17 41.27;Siping 124.35 43.17;Zaoyang 112.75 32.13;Xiangyang 112.12 32.05;Shayangzhen 112.59 30.71;Wuning 115.1 29.25;Guangji 115.55 29.85;Qianshan 116.6 30.6;Lujiang 117.28 31.25;Dachang 121.4 31.3;Tianjiazhen 115.42 29.92;Jining 116.59 35.41;Neihuang 114.9 35.95;Qixian 114.77 34.55;Weishi 114.19 34.41;Zhongmu 113.97 34.72;Bei'an 126.5 48.27;Changshu 120.75 31.65;Pyinmana 96.22 19.74;Suixian 113.37 31.72;Shanggao 114.9 28.24;Douliu 120.54 23.71;Wenguantun 123.47 41.88
Heihe 127.5 50.24;Mudanjiang 129.6 44.58;Ning'an 129.47 44.34;Boli 130.57 45.75;Tumen 129.84 42.97;Suifenhe 131.15 44.4;Suiyang 130.9 44.4;Yehe 129.55 44.5;Tongliao 122.26 43.62;Mukden 123.43 41.8;Chengde 117.94 40.97;Zhalantun 122.74 48.0;Lüshun 121.25 38.81;Jilin 126.55 43.84
Beijing 116.4 39.9;Beiping 116.4 39.9;Tianjin 117.2 39.12;Tanggu 117.65 39.02;Hebei 115.2 38.3;Baoding 115.47 38.87;Shijiazhuang 114.5 38.04;Yongding River 116.3 39.5;southern Hebei 115.2 37.1;eastern Hebei 118.2 39.7;Nankou 116.1 40.24;Chahar 114.9 40.8;Zhangbei 114.7 41.15;Zhangjiakou 114.88 40.81
Datong 113.3 40.08;Baotou 109.84 40.65;Suiyuan 111.65 40.82;Shanxi 112.3 37.4;Taiyuan 112.55 37.87;Niangziguan 113.88 37.97;Linfen 111.52 36.08;southern Shanxi 111.6 35.6;South-eastern Shanxi 113.1 36.2;eastern Shanxi 113.4 37.8;Yuncheng 111.0 35.03;Pingxingguan 113.98 39.34;Xinkou 112.65 38.57;northern Shanxi 113.0 39.6;Taihang 113.5 36.0
Shandong 117.8 36.3;Jinan 117.0 36.67;Qingdao 120.38 36.07;Tai'an 117.12 36.19;Linyi 118.35 35.06;Taierzhuang 117.73 34.56;Tengzhou 117.15 35.08;Xuzhou 117.2 34.27;northern Jiangsu 119.0 33.9;Henan 113.7 34.2;Luoyang 112.45 34.62;Xinxiang 113.9 35.3;Kaifeng 114.31 34.8;Zhengzhou 113.65 34.76;Xuchang 113.85 34.02;Lushi 111.05 34.05;Qinyang 112.94 35.09;Queshan 114.02 32.8
northern Henan 114.1 35.8;Yancheng 114.0 33.58;Lingbao 110.88 34.52;Laohekou 111.67 32.39;North China 115.5 38.5;Tianjin–Pukou railway 116.8 37.8;Weihai 122.12 37.5
Shanghai 121.47 31.23;Wusong 121.49 31.38;Luodian 121.35 31.41;Chuansha 121.45 31.48;Jiading 121.25 31.38;Taicang 121.11 31.45;Suzhou 120.6 31.3;Wuxi 120.3 31.57;Yangzhou 119.42 32.39;Zhenjiang 119.45 32.2;Nanjing 118.78 32.05;Pukou 118.7 32.12;Wuhu 118.37 31.33;Guangde 119.42 30.9;Lake Tai 120.0 31.0;Baimaokou 121.05 31.73
Hangzhou Bay 121.35 30.72;Hangzhou 120.17 30.25;Jiaxing 120.75 30.75;Jinhua 119.65 29.08;Ningbo 121.55 29.87;Lower Yangtze 119.6 31.7;Yangtze north bank 119.6 32.5;Yangtze valley 117.6 31.0;Anqing 117.05 30.52;Hefei 117.28 31.86;Lu'an 116.5 31.75;Gushi 115.67 32.18;Anhui 117.5 31.6;southern Anhui 118.2 30.9;Huai River 117.36 32.93
Dabie Mountains 115.4 31.3;Wuhan 114.3 30.58;Hankou 114.28 30.6;Wuchang 114.32 30.54;Hubei 113.6 30.7;Xinyang 114.07 32.13;Yingshan 113.82 31.62;Yingcheng 113.57 30.94;Anlu 113.69 31.26;Yichang 111.29 30.69;Jingmen 112.2 31.03;Dahongshan 112.9 31.5;Xianning 114.32 29.84;Tongcheng 113.82 29.24;southern Hubei 114.1 29.6;Huangmei 115.94 30.07;Ruichang 115.67 29.68
Jiujiang 115.99 29.71;Hukou 116.25 29.74;Lushan 115.98 29.55;De’an 115.76 29.32;Wanjialing 115.6 29.35;Nanchang 115.88 28.68;Anyi 115.55 28.84;Northern Jiangxi 115.7 29.2;Ganzhou 114.94 25.85;Ganxian 114.94 25.85;Hunan 112.6 27.9;Yueyang 113.1 29.37;Yiyang 112.33 28.57;Changde 111.69 29.03;Changsha 112.97 28.2;Hengyang 112.6 26.9;Shaoyang 111.47 27.24;Baoqing 111.47 27.24
Quzhou 118.87 28.97;Shaoxing 120.58 30.0;Jiangshan 118.62 28.74;Lingling 111.63 26.23;Dushan 107.55 25.83;Xing'an 110.67 25.62;Changning 112.4 26.42;Chaling 113.54 26.78;Southern Hunan 112.8 26.0;Western Hunan 110.6 27.3;Zhijiang 109.68 27.45
Guangzhou 113.26 23.13;Guangdong 113.3 23.2;Foshan 113.12 23.03;Pearl River delta 113.2 22.8;Daya Bay 114.6 22.65;Conghua 113.58 23.55;Huizhou 114.41 23.09;Haifeng 115.33 22.97;Shantou 116.7 23.35;Shaoguan 113.6 24.81;Jiangmen 113.08 22.58;West River 112.4 23.05;Hong Kong 114.17 22.3;Hainan 110.2 19.6
Zhaoqing 112.47 23.05;Guangxi 108.6 23.6;Nanning 108.35 22.82;Qinzhou 108.62 21.95;Guilin 110.29 25.27;Xinhui 113.03 22.53;Wuzhou 111.28 23.48;Guixian 109.6 23.1;Gongcheng 110.83 24.83;Yangshuo 110.49 24.78;Dongkou 110.57 27.06;Yushan 118.25 28.68;Biyang 113.33 32.73;Chuxian 118.33 32.26;Fuzhou 119.3 26.08;Fujian 118.0 26.0;Huzhou 120.1 30.9;Changzhi 113.1 36.2;Liuzhou 109.4 24.32;Quanxian 111.07 25.93;Yishan 108.65 24.49;Suilu 107.8 22.5;Xiangxian 109.7 23.97
Lang Son 106.76 21.85;Dong Dang 106.7 21.95;Tonkin 105.6 21.2;Hanoi 105.85 21.03;Haiphong 106.68 20.86;Northern Indochina 105.8 21.3;Northern French Indochina 105.8 21.3;Saigon 106.67 10.78;Southern Indochina 106.4 11.0;Phnom Penh 104.92 11.56;Cam Ranh Bay 109.2 11.95;Bangkok 100.5 13.75;Thailand 100.5 14.5;northern Thailand 99.5 18.3;Nakhon Nayok 101.2 14.2;Lampang 99.5 18.29;Kanchanaburi 99.53 14.02;Mae Sot 98.57 16.71;Thai border 99.2 19.8
Singapore 103.85 1.29;Johor 103.5 1.9;Kluang 103.32 2.03;Kuala Lumpur 101.69 3.14;Malaya 101.9 3.9;Northern Malaya 100.6 5.8;Songkhla 100.6 7.2;Medan 98.67 3.59;Padang 100.35 -0.95;Palembang 104.75 -2.98
Java 108.5 -7.0;Merak 106.0 -5.93;Batavia 106.83 -6.17;Bandung 107.6 -6.9;Kalijati 107.66 -6.53;Eretan 108.08 -6.33;Kragan 111.62 -6.66;Surabaya 112.75 -7.25;Eastern Java 112.4 -7.4;Cilacap 109.0 -7.73;Timor 124.5 -9.4;Kupang 123.6 -10.17;Dili 125.57 -8.56;Sumba 120.0 -9.7;Sumbawa 118.0 -8.6;Lesser Sundas 121.5 -8.7;Ambon 128.18 -3.7;Ceram 129.4 -3.1
Halmahera 128.0 0.9;Morotai 128.45 2.3;Miri 113.98 4.4;Kuching 110.34 1.55;Tarakan 117.6 3.3;Balikpapan 116.83 -1.27;Banjarmasin 114.59 -3.32
Rangoon 96.16 16.8;Mandalay 96.09 21.97;Myitkyina 97.4 25.38;Hukawng 96.6 26.4;Mogaung 96.94 25.3;Meiktila 95.86 20.88;Sittang 96.87 17.45;Kyaikto 97.02 17.31;Chindwin 94.7 23.8;Imphal 93.94 24.81;Irrawaddy 95.5 21.3;Shan States 98.0 21.4;Shan hills 97.0 20.8;Arakan 93.2 20.6;Southern Burma 97.4 16.6;Moulmein 97.63 16.49;Longling 98.69 24.6
Upper Burma 95.4 24.3;Homalin 94.9 24.87;Kohima 94.11 25.67;Ukhrul 94.36 25.12;Thaton 97.37 16.92;Yenangyaung 94.88 20.46;Tiddim 93.65 23.37;Bishenpur 93.78 24.63;Monywa 95.14 22.11;Myingyan 95.38 21.46;Pyawbwe 96.05 20.59;Indaw 96.15 24.21;Mawlu 96.27 24.43;South of Mandalay 96.0 21.6;South-western Burma 94.7 16.8;Pegu Yoma 95.9 18.6
Toungoo 96.43 18.94;Lashio 97.75 22.94;Western Yunnan 98.7 24.8;Wanting 98.07 24.08;Akyab 92.9 20.14;Burma 96.0 21.0;Lower Burma 95.6 18.0;Prome 95.22 18.82;Pakokku 95.09 21.33;Bhamo 97.23 24.27;Mangshi 98.58 24.43;Namhkam 97.7 23.83;Hsenwi 97.98 23.3;Mohnyin 96.37 24.77;Tengchong 98.49 25.02;Songshan 98.89 24.75;Katha 96.33 24.18;Pegu 96.48 17.33;Taungup 94.25 18.85;Shwegyin 96.95 17.92;Ramree 93.75 19.1;Maymyo 96.46 22.04
Manila 120.98 14.6;Luzon 120.9 15.6;Northern Luzon 121.2 17.2;Southern Luzon 121.6 14.0;Aparri 121.64 18.36;Kiangan 121.08 16.78;Cagayan 121.7 17.6;Balete 120.95 16.12;Baguio 120.6 16.41;Lingayen 120.2 16.1;Bataan 120.45 14.65;Corregidor 120.57 14.39;central Luzon 120.8 15.4;Lamon Bay 121.8 14.2;Hills east of Manila 121.25 14.65;Yisuhe 112.927 27.765;Xiangtan 112.9 27.85;Dutoushi 113.196 28.049;Vigan 120.39 17.58;Bali 115.22 -8.65;Bicol 123.3 13.5
Leyte 124.85 10.9;Western Leyte 124.45 11.1;Ormoc 124.6 11.0;Limon 124.55 11.25;Mt Pina 124.5 11.15;Albuera 124.69 10.92;Cebu 123.9 10.32;Panay 122.6 11.0;Visayan Islands 123.3 10.6;Visayas 123.3 10.6;Cagayan, Mindanao 124.65 8.48;Davao 125.6 7.07;Mindanao 125.0 7.7;Cotabato 124.25 7.22;Davao hills 125.4 7.3;Agusan valley 125.75 8.4;Zamboanga 122.07 6.91;Bokod 120.83 16.5;Jolo 121.0 6.05;Philippines 121.5 14.0
Rabaul 152.2 -4.2;western New Britain 149.5 -5.6;Cape Gloucester 148.43 -5.45;Guadalcanal 160.0 -9.45;Buin 155.7 -6.75;Bougainville 155.3 -6.2;New Georgia 157.3 -8.3;Wewak 143.65 -3.55;Hansa Bay 144.85 -4.2;Madang 145.8 -5.2;Sattelberg 147.75 -6.5;Lae 147.0 -6.73;Salamaua 147.05 -7.03;Saruwaged 146.9 -6.3;north coast 146.2 -5.8
Driniumor 142.5 -3.2;Prince Alexander 143.2 -3.6;Sarmi 138.75 -1.85;Biak 136.0 -1.0;Sorong 131.25 -0.87;Manokwari 134.08 -0.86;Noemfoor 134.9 -1.0;Gona 148.3 -8.6;Buna 148.4 -8.67;Kokoda 147.74 -8.88;Isurava 147.75 -9.0;Ioribaiwa 147.5 -9.3;Oivi 147.85 -8.87;Kumusi 148.1 -8.5;Giruwa 148.35 -8.66
Saipan 145.75 15.18;Tinian 145.63 15.0;Guam 144.78 13.45;Truk 151.8 7.4;Palau 134.5 7.4;Peleliu 134.24 7.0;Chichijima 142.2 27.08;Hahajima 142.16 26.65;Iwo Jima 141.32 24.78;Kwajalein 167.6 9.0;Eniwetok 162.3 11.4;Tarawa 173.0 1.4;Makin 172.95 3.1;Midway convoy 157.0 22.0
Attu 173.0 52.85;Kiska 177.5 52.0;Shumshu 156.3 50.7;Simushir 152.0 47.0;Kuril 152.0 47.0;Karafuto 142.7 47.3
Anyang 114.35 36.1;Handan 114.5 36.6;Dezhou 116.3 37.45;Cangzhou 116.85 38.3;Lanfeng 114.8 34.85;Bengbu 117.38 32.92;Jiangyin 120.27 31.9;Jinshanwei 121.34 30.73;Mufushan 118.8 32.2;Miluo 113.05 28.85
Hulin 132.96 45.765;Batangas 121.058 13.757;Bontoc 120.977 17.087
Wuchakou 120.308 46.741;Solun 121.283 46.6;Dupax 121.106 16.308
Tancheng 118.338 34.615
Xichuan 111.481 33.135;Xixiakou 111.479 33.308;Nanzhao 112.434 33.487;Xingtai 114.493 37.062
Humen 113.67 22.82;Haizhou 119.13 34.58
Shangqiu 115.656 34.414;Amami Oshima 129.333 28.25
Cabanatuan 120.966 15.486;Carranglan 121.064 15.961;Kasibu 121.296 16.317;Yongcheng 116.364 33.936
Suxian 116.98 33.64;Huangchuan 115.043 32.139;Shishou 112.4 29.72;Changyang 111.16 30.5;Shimen 111.37 29.58;Yingtian 112.9 28.84
Mengcheng 116.566 33.266;Zhengyangguan 116.533 32.483;Macheng 115.022 31.18;Huangpi 114.378 30.885;Shashi 112.245 30.307;Cili 111.131 29.426;Jianli 112.897 29.812;Linxiang 113.44 29.481;Ningxiang 112.56 28.258;Xiangxiang 112.533 27.733
Zhongshan 113.379 22.523;Siem Reap 103.861 13.362
Cap Saint-Jacques (Vung Tau) 107.08 10.35
Malaybalay 125.128 8.158;Surigao 125.495 9.789;Cauayan 121.772 16.935;Puncan 120.991 15.907;Bagabag 121.254 16.607;Antipolo 121.123 14.626;Naga 123.181 13.619;Los Banos 121.242 14.17
Liangxiang 116.133 39.736;Zhuozhou 116.005 39.484;Quwo 111.509 35.691;Aitape 142.349 -3.137
Sapporo 141.35 43.067;Ijuin 130.4 31.617
Sanya 109.509 18.254;Magong 119.586 23.565
Yanji 129.502 42.888;Makassar 119.432 -5.149;Bauang 120.333 16.531;San Fernando, Pampanga 120.684 15.034;Bambang 121.107 16.387
Dalat 108.442 11.946;Taiping 100.733 4.85;Ipoh 101.083 4.584;Bukittinggi 100.371 -0.309;Menado 124.849 1.482
Dunhua 128.229 43.37;Hengdaohezi 129.069 44.808;Tonghua 125.926 41.72;Zhengjiatun 123.501 43.511;Pingfang 126.632 45.596
Naguilian 120.397 16.534
Kalaw 96.565 20.635;Hsipaw 97.3 22.617;Paungde 95.506 18.492;Taikkyi 95.963 17.314;Allanmyo 95.215 19.368
Taunggyi 97.038 20.789;Sahmaw 96.794 25.225;Mongmit 96.669 23.11;Myitson 96.555 23.271
Bassein 94.732 16.779;Henzada 95.457 17.649
Pa-an 97.635 16.89;Kalewa 94.302 23.198;Wundwin 96.028 21.094;Madaya 96.104 22.211
Jixi 130.962 45.293
Fengtai 116.73 32.708;Liuyang 113.627 28.159
Ruoxi 115.33 29.32;Chongyang 114.04 29.54;Liling 113.5 27.67;Pingxiang 113.85 27.62;Youxian 113.36 26.99;Leiyang 112.86 26.4;Qiyang 111.86 26.58;Yongfu 109.99 24.99;Hechi 108.08 24.69;Nandan 107.54 24.98
Daoxian 111.61 25.47;Pingle 110.64 24.64;Bazhai 107.78 26.22;Puqi 113.88 29.72;Lianhua 113.95 27.12;Anren 113.27 26.71;Yuanjiang 112.568 28.973;Yongfeng 112.169 27.455;Dong'an 111.33 26.474;Hongqiao 112.108 26.768;Pingjiang 113.578 28.704
Qingyuan 113.033 23.7;Danzhu 111.255 23.832;Sihui 112.686 23.368
Laibin 109.222 23.747
Xiangcheng 113.487 33.854
`.trim().split(/[;\n]/).reduce((o,s)=>{const m=/^(.*) (-?[\d.]+) (-?[\d.]+)$/.exec(s.trim());if(!m)throw Error('gazetteer: '+s);o[m[1]]=[+m[2],+m[3]];return o},{});
const keys=Object.keys(G).sort((a,b)=>b.length-a.length),esc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const rx=keys.map(k=>[k,new RegExp('(^|[^\\p{L}])'+esc(k)+'($|[^\\p{L}])','iu')]);
const FIX={'Shanghai area; exercises in Kyushu':['Shanghai'],'Dong Dang, Lang Son, northern Indochina':['Dong Dang'],'Panay → Cagayan, Mindanao':['Panay','Cagayan, Mindanao'],'Northern Luzon: Cagayan → Kiangan':['Cagayan','Kiangan']};
// first-named place in a part, longest key on ties
function one(p){let b=null;for(const[k,r]of rx){const m=r.exec(p);if(m){const at=m.index+m[1].length;if(!b||at<b.at||(at===b.at&&k.length>b.k.length))b={k,at}}}return b&&b.k}
function route(place){const f=FIX[place];const ks=f||place.split('→').map(one).filter(Boolean);return ks.map(k=>G[k])}
module.exports={G,route};
