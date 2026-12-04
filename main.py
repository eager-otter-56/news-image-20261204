#!/usr/bin/env python3
"""news-image-20261204 v2: one image summing up Friday 4 December
2026's world news, drawn after the merged composition of the two
current #1 pages (Dec 3 and Dec 4 editions).

Python 3.13, standard library only, no network. Writes
$MAKEFUN_OUTPUT_DIR/entry.png (1024x1024, mode 0644), byte-identical
across runs. Liberation glyphs are baked at the exact sizes used and
blitted 1:1 (payload below); scenes are drawn editorial artwork.
"""
import base64
import json
import os
import struct
import zlib

W = H = 1024

# ---------------------------------------------------------------- PNG
def png_bytes(rgb, w, h):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    stride = w * 3
    raw = bytearray()
    for yy in range(h):
        raw.append(0)
        raw += rgb[yy * stride:(yy + 1) * stride]
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(col)

    def rect(self, x, y, w, h, col):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(col) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x, y, w, h, col, t=1):
        self.rect(x, y, w, t, col)
        self.rect(x, y + h - t, w, t, col)
        self.rect(x, y, t, h, col)
        self.rect(x + w - t, y, t, h, col)

    def grad(self, x, y, w, h, top, bot):
        for i in range(h):
            f = i / max(1, h - 1)
            col = tuple(round(top[c] + (bot[c] - top[c]) * f)
                        for c in range(3))
            self.rect(x, y + i, w, 1, col)

    def line(self, x0, y0, x1, y1, col, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x + a, y + b, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, col, fill=True):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            span = int((r * r - dy * dy) ** 0.5)
            if fill:
                self.rect(cx - span, yy, span * 2 + 1, 1, col)
            else:
                self.set(cx - span, yy, col)
                self.set(cx + span, yy, col)

    def poly(self, pts, col):
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), yy, int(xs[i + 1]) - int(xs[i]) + 1,
                          1, col)

    def tri(self, a, b, c, col):
        self.poly([a, b, c], col)

# ------------------------------------------------- baked glyph atlas
# Liberation Serif Bold / Sans / Sans Bold at exact pixel sizes.
# ATLAS_B85: zlib-packed 1-bit atlas (1024x301). ATLAS_META_B85:
# zlib-packed JSON {key: {"m": [ascent, descent], "g": {ch: [x, y,
# w, h, adv, dx, dy]}}}. Payload lines are spliced in at build time
# from the local bake (bake_atlas.py) to keep write steps small.
ATLAS_W, ATLAS_H = 1024, 459
ATLAS_B85 = (
    "c-rLM4UikxeIWSP^M-h%1VodPE5TS$_vj;%@=*yW`eZ1E(4<7!j#rNDOSW#4Z0*fxWGbms#bA_LHA85+A<%>rj|j<5ZikUf%677~xyt1vE48JoRm29t4CE}WvF~oL<d4ie7%Gi#<JI)+cr!hoX21LY-|NNzGs7>@in9q4jmaT^AJF~!z5oAxwXkY|#)~9FNJI#82@MI+Ik}w>)5X6Bj?f7yQ=gE4IGi}}2kM(5Bzj;9!F8W7pZM?`vO@^*Jp3;_i^%5@%Omg{_!ASZBLt!Fi~#<N;7=aGhX9{?=)+S8yo)K|*_^x``&#G-_=9i4O9CoFD)3`U-xBCM5wRjIG~w-TfOmcwE%*u`q0iBWS2zORNBA4QiND2<Y1Vw@>+p#TcnSOu<JwZ})5sC<EqqJB_l1|k|GTj-(D%TB--hrU@)*4HtLR7gHSi0<kznvkR|C=#BGk~g&=*1-0Oi|oxXd~yCHw{YY|c&V6n!Cm?pUrBP%dgdyiP}7i%dY8p;e8nS_I!zI}dMq8a|x|AJOqlU!4i~d>#`dqM;67o09?yNJfM65&Kp2;jo%DPKr<p;N&x|*SW6ivF~t=N2ccl)OBheo>TN`z`$<>W-~Nf=)?OG1eoi%1Wy;(KKc&VLsFvf?cKzOQl`hghCUoK6N;EkNXXEKznBdZ&%eM@r18*f3h=F#hv#&|uLWi+_Dw8y@aD|5JS?tZ;#(Y!1(L!`eE5&{`}*rs7Q7}v9}2W*X@NOsxjnxb>YYXD<5#f!92P=m5LOS&ZlHJZ{KK~<M2iT67r>VwQ-mzVK72a#ot_U@jn?y-Yn#Un^x?PYQ*Vj{=GzYV#KD3{(PsfAW*2=2ecfj{!dPG~26_j|zZMs07kxaq7SWc1*!QFl2O{?2e`8<QICINZCIi04H~dhCk_|o-Nu8k2H~dGX&uNb6%J<>=m!}^K0E7Qb{1egUq;LApX5Sk0edWU`iT#jFX(EVyIM%fgzHZN7Mc-7uucNO@9#I7V{)n$KU9BBTpTnt1fe+<|%V(tEfGB@T`K81s5u7^sx^VVX{TKTI`Vuj@wy1pg2Lq~t*q5hY76AAsIQK+%Y2u4bK9q#S&yX%$wo}pvPF{bs3018oYYM*-`)rHv^?W#F=wj{S;^#1VMfvqmoqzZ>+3c%F&nMtxB`(mf2E>B%kG?#sI_>vqyXP0>`Nw~O|CA5EH@$%9A@gW0ihUw|XfYDsjs23Ws)e)R<NHG0VV!#0IW5GBFMSp;so<M)R!83&^x<PG9}b3v#}9l)mEY|18Twd54)|7vK$T<QX_Utb{W%N#RX*SY3K#c=U!j57R=yki8v4E_HhibL$=3#a0!7ezok0CtL_cD}lYYa5>z~Od8UsEQ`Wu96&B39uH+&wyBYyvu4@H=HI@Vr76WXPHXd3FW)K~%d_#O>e{|}Qv--Yjkg-$?=2!$)qLaUyffAxS<<kYwhCDzMGADg|)@S**+@#Q|W9pIbiWcx=3eaD4HO!{zfz`^z5?bW};)t@X{f<gm=K9PRV=VPU|**7$93K!xJENf8fgwpra^)DaAo)6V7{LMF5gryqKH8w;6RCXKJKNHL|&^HJ;P$;T{K1K~&d`=?G*Ey7%i}`q%hz<X&MV9BdnlFP77WkI8QU956>PzV7q)(jAg?%h?2K97oDd98(bUnJ5A7a&kJ_K&yQ?6nB!PY{@>(&3n1bT`|AL<#X|CR^O|2Dpg**v&tmW3Akg!Ftn_BB}r`LPepJcsfRA=r8dF-p?@!AqG}f%*!<I_c|c+mt`50>GlW{#97%hEqBhQ2AZR$FM^8x%5wi50^NcGe@jP7#YXyKeU&+3(c7BS{UTP0Y86XKc{?x;VP>J7PM8J3;P&W=*!Y~Hhg_?y+8ih@FC>o7xJ-r?eihNh3n9_OwU>lu#gY<e(Ymd!PfEl%GW*J#{^(KGB@Hs^s5*2Npk&Jyx-U1HwH!DT=OsJLy;Wx-PjMY`VWb$prjwbVIgHi`u(K++wfKCb`#&U<fV}K$-|G^KZ^|dX6!Fx)JiHzeWrX9YA2}8zz;Y3SXKu84E&}jeFn#j4f-07{i#0x6#7K^5PvaG9!pYy|5C~~2=DoDDJSiJCT{;X`EcND@K1Ymdtb&smBcSA-%5OfKDHHO@&(c_ZuR*VzbH#L_;6|i>1&vPZSiIN2M3gG_z=~W&|kr}Pj~xHSL{PLs|V6|Hv3lMJLp5)fxa(~KiTS2Pm}R4yrB#qm|uoC1^g-LyWpGsI{Kz(Lxh+3p7doUt$ZH)Liy#4?!ve9O>8~+g?xxl8NMa+ZH&`;KD_HxpKp3_{h6MReu(v7fZ17+e`Mk~F81A?Pd&W;FuS>s4>k9yD-(X@yJ75m*f8`S7Wz(?<HrqU{BJ5>=6{B)qWsN1BsrcYeMi>+R-X^$1HKOnbo5Q>YZ3F&hiazlLfQ5EeXch#6r-;4EgxQ^(~x2)u6(?fd%mxHNcI8?KA4d4hvg3V5jHb(=;N{Ur&vgR2bv>@Kc(*t_>h7x$n1$lnE!il8ZcSMJ_GCsa0vv48|UB8ppTs&A-pe?ZyA3M`i@l-VhQ6>EK3l41vC)g)6i<k@Orb~2xToMP6^rXLPXO45n+c6=KsC&4{@)ZvCzl<6|pS%CSS*H5vqI@Vp{?tm59oizb2whKBT`Tye6Q;!Eq2OGjQ;XBt9O9-t~`hbfzRbU*K|q;9wiyL<7&i!Wh<ovH^onA%a2Qgt$QdFZ$}lI9r}G_@SNSA$}C~p$WzrR^Pv7h-~@QGkYaX1zcvZkxcbIF7*e0BR}uJBkBK2-gWTvf$xy3cxe6=zQ7U#uh7DQ3gycE;7VU02I_Bel|EKS+7-PZGx*o3feP))AMoj^dsTjLRlY?wwTM^fTiVt6&?1zs=J=b`zbao3=vAFSz0R-7r$SuS7hrSlRry2+@2W1~rK{srHF_0~x5<z8aXa~^@sJ}J3j#vB^Uyw<5e{s~2GtU$ag;<hRB{M~s=f@_1nR0C_nh-Ml(LS=I}s~FFwwyF7~&*hLX2)jkdr_X4EdKC$|{~kvXPHe_u2TxeSy9y0yS7-3SUJHaBW?dZ}<EV^Xn@57<<VcE{yUaoX5P^f|o%w6F3oeTFT%AyEy>CkL!Sd{h-*71%JU#>Dae0vW36v%d+vdI7Uwldz%{Q2R6REBz?;bu)9R{E@B+Z;jmhZo*J*f907x7?D&=eAznOAfCtRS&N~-g5z1aX2*Ke)awh{ZM@Gjn42UAB2LVVCf<zMsP~dwNApjAkSHSKf<(nRto!~@ZOd6PNpRF}z6*1`RuJW<lGQdR4mstyB9ucMw@If><-mX6AV@O<tsK>+s3<xVL8HjI94+oRtFot=a^tA|M^1!P5%x?)<AO?Js4EP)qf9&uDA0u{8KGh;@!^dm@{VB}4FhK*~&cKn6{YO=G%sm}_$N|uIFr94&Tm6#qZ`kl<b_-uy;HTsGRJU{?A94bjJwZIL!yz}&Uv*VH2JenZXt3eW;V(A%mDm?JbfXEs&o{9%LHbk5PbnW>j|bjSzL)sHfKSRK_O-<4m_Kgz{Q-Xg5^mYABYiGE2owVF(>))4=qk%M;G{$8GT|g-;HUDnZqf|(`vQG)t53P|bC4;_1=?Ild`tO6SeVSmJ{|BgJs(G^Wg)<n&(pX1a-c@~=5{`IV)Xg#*bfJNS)?7A+fxq`Oao2f"
    "8W6<7SJv?)^nBXn+xp?QK89@4cRbbrKkD~Abs!v9_A_qvp}32aL=^(K3O4z===a6;zDWlBmLNEChyBZ%z_e3-5H)a|_!O&H^zm{NuV4+2op!>5d>yi8>hdJP@tr!BW@4^h&@U!FWbp8wP2oyE8uTrH&@bY5mOf^LRP_7I_2XW7IR2+Y^c`_QKN|GCZGCK2`g}nO%D3^X6IBRtq+9uL<;e;NXlOie*cWFY;HPMCYt!{FyUC?*azpyw7GD!`hC<JWzuWi^r@1YAmEipw_ydz*k3>2SsiO}Sj^m+EBOQGB6b)7X;EaUWUlB?9GkxhhJn?Ci_>pXg2Yq;k^i4T{auN^1CZD12It}ol5KF&~hhe~972cq4`H8Q(&_db%nX-9~eJBrQe8wqW#%mw_Z_6-4`9|Equ;DZ5<0z)=0qFNd&)0(@`ex5JV;`Ta%LyeLzC5Pz)Yx}Iya>UEdT5i6Lw4AYD}7ByE&b<Tc8Lu5LF_~Pk@&uv+S2nK4+lPDAKwu#0zL7I*sHSPw^eH*eIocKKXl^yKgU8FeLd{?Jn=m|cW$5GL?0SM?D&u50HW*^+1?MN@5t}(kxhPJ1%p0|dOnHIKNfLktAA2o<8dbuUWBIXzw}9DW8YEFHxnO+$mtf}H^bPck&ix2eAQ!(J{EDDDb(|=4i=h|4E?)>8o<QQu&v(>We{PZ&$jydW?yXUYXd&EaN-qq9{j_J4?&Rf%McxG<Krm08ZaL8qu7Vg2Yqd;uZnn|Z?0ga5wi2}F?_5*OjSF8Z<EN6hj3_Uq2CeO0>>|rh5A=re*^8W81%_DeyDohHhhe5oIv)c;j^VLw)jxxgU=z?;23{H`>$_}e`Sh8NCA9L`i^g@_OItN^mXaucp#ie(epJP`xv<|NPnY$Yf1W+I3@ehed+T}z9xqY!6zGj-2Rie{fG8$e8AUbMkbR58I3ESXbYGVZ1izDIOYWBK8%A{_#ZVfZy^4Y!*!(G^Q}H##XnH9mvI<U9*&-G`RL0G1bw>IC(0)(h?f7;??VnT;5)AL%_RPm=UfHC=zFm*d)T-7@Vjk&Z18)&wvF%jgTB7Sm+g)6>4tC0&#lV_V8b`I^VK{eS^t;=J`Su{LF`*3_T%_pj+m%Z=aq37R$doaxzG*Yz(ayQTqN|8K67cG57{XSI9x*fp3l%X2Yd$_dgWt~A%`{91xaKert026`k9ORs+WAjM*%7z<r~VUN&crsY`oYvUFCaIu@4^z{%FgCp?n>DeT(n*`KI*a{J-15Odkq!9pV8WgLwzyB*@#~9UV`O*kJyP&km=E<x*_Cu}464bxR+Q2VTG!p+G&ejjs~E0YC2lSeJ7{J%+<2VnuMMfw2EYgK}LJt{Sn?uouHKh2tWGmn`->C?DskF$j$XURGZ0vn@Uu^m(5jpidJ&t$fVq<z!VEH;1vWz9EjGU=tFk0jlkMchIj!vL!HM-(`J$tQYLAG?S4LGwD&alHX7{sNyTXxU~m*vo8ZKO?GCHB>unrk%`_glXh8MtKic?KmI0SRpt+oF2t4f@#<I9r7Fj72M6ZV=T_g^iRk8GyLa8+^l+}Qi=9P3T>r}Z^nbLzc17johwrO|;j;bUO3&COAI_D$9j+s=ez?B%BldNl{G)qdnKB4%3za>ZE>7`s<TN_jPGxXf8Z^vMd5M<b)&l0fbD|xJ&|1Wq4eJXy`A6&GEM|d24MHq&s=Jiz3Ls9i0>;y1h>3_|K(4F#*^vfs7Gj!)m5@bP7pLDvW*|6Zy34|a6i+PROwK6?f#EM^zi-W9=S66>!8g|za4HFHuWa~>T*uzG<p_gJcvFbWz-K-QaZb9Nr|l;`hQt_p3GAaX*P-q8tyOG6IgYhJj%4}5WZ>g;M}ZTO@qk1cw>V=}2uEs72uyrBH{e?qw<!3K(L`1V!CYNLkX}UaE>sR+1Xfe{YBqPDkDVa`XW4M8?wi<Q0v~%>lpwKCzMG*CmSr@E*B~mx>CG0-)fWMsTkrQni&x;7nh-utRZ4JD(Z{|c2d5UBA;sYkY@j#!kqJ-3=}HdH>jbbGv2{_=V&4Hj#O`GQp+48qcc>SUAf$7B<JGL=Tg!o7MV}jGUH2?GB&=aC0+U_ju}?Pn0j4+@^e4VNCg3~D_YCw6BI<B4W*CIK=xe^i2K+9!mbr<2_NJHd8B@yv)c4nA>{_reSJRab<&VccQ@)Qq#GcuS(63iW6G|ISxASsZNI9e@4fIoq&&@`ouWn#1&s^apB6LV!Gn`Rh#>ndYn{v+6fN$W;+kRj7Bjty9PS_MKsY?8aVtOzSU&p{6c;!Rf+~?D_$5y=({F`sN;8)iIH7^}Xyql9LKKedh-0`esvf0NKU1k^kfI5k9@<QxG>J?zWbL=xgy#b#tLT+Hei9z4R(K{Yr|FUxweaI7x3;D}%;CsHBL>&7Beo?^2P5Qp_Jvva)(>AAzzC#T33HT0|^P7`)9G;w&e(vJFz7qRE;^VwK^syf|EXZ*m@af?6JMaVef5$6n93p-$*CRDIJ|R^;9K7Ns{MFcxVqeF3k9wca)%CYIP?`%_J9NAv#bWL2Q0p-w27I#NM;Gw}=|lRp;X8U*mR%p<TNm)_p<WLi4)s4~(>lC1)$<)+W{eh&oD{(C;s7hu#~Ri(7xF#jvjD)I=!fuW%NR;;=fgi+EOI)&37?x(;6mW3WIh*E$gJmMm-&)R@Gk0`1ODeXeCL9G1wO(eR6E#OLH+EflI00-N)kW9u?bwK2zf2kfA$5BKZC|d`ZVOknu)k<s?m41_i1QD{n2)9?6@@pZEa)44|Sco@}U^W-WtbK_3wp!t>>TjVqeI}LAc(wzUJ>EfqsmPqtCdk{}P{U^0^iJ{#Jic`2-J-^aTbK5Hc7S_xq;($uSPB|9id_`%n$Z?l5TV(AW6Z`X}-A*vAY&E~YEuk%zx(c=2Csrl2hKvi;le+ljAnl?O|odfU{$vClU9_7(XU)H%K6CGm-<dVM}~x3)iV{X0(mco8Em5$19^t|!l+)(jywaWCOR{8JO#__cmtA83D6``b!<E@VNGoqRZKhYLC_7yNoalZ7`I_96aLgKZb{%>iG<9|JxfcL#llA#onN<+4ya#pMwA#mirsP&NBw(05vHzwd7KtC94}(#P)dDV)lIGqtfd5PWvZzYJeyqls^cp5N~GtpOk7PwvFNjrF)LPW!Qs$08yoP6xik@$dOo;zR76_|_un^PxCLIQ_^JR_KHfe`6PysN-zyDc!}XK$dK<n5QdWN56VG<*(moLGSomOZ~p!iSK}~3)htMjnH@CgUIF7a<!7H_s^KToa?XOheO*+e6iUl{V|HU;1lb-oOT@$aiJNTSL}1E72ycGr$*~~{+zExTRJeHB24-&x4g9)Se&|O{o9*G-Sf>0`TBN#Z&l$oeop<vrTo+uzZv`SP*zg^1sC(T=}EXe-`&O+SMHlzknzIh_|`T)F1|va4fv2)UBqYpJM=wOOwEqi@SWHX2K?w^{?<pid^x_E`0;WF<wFC$#n-OX_b<oCRbXoRkF()J=2gLQO@F`_SLVm>cL|>brFi~H@~#{w8p!=J27Pj+zIQqPmQHSvJccteJ+(-}3B<ba^%c<+ON0ITYP2A_M9p#uU)$mf;X@nL!9_861jWUD^HP1jm+<9mh`|=|v@a*)2A9>dc-8)v10pBAct5nB%`5e{uTB1*"
    "{Vj_t{+@mE!}DeT-xWVLy<}MD@6<PI&ETs2)I0a}^#%W`kAKSa-l<R57rd)3f6RKvKB4d6rPgNu3P(b(+UHj@vUv6W=F`oBzhD0!(nGF{v=-EKdqQ#kMMJIfz^*H~ywsy@;W?*70}j)Xcx{NBNGm6Ts>Q^(Hy5;|F7CdCU0R`BucG5dNEXfnqH+T=T)rB@E9E>+nHj@-0V|ZRiG|n?vD1xWJB>bDl)k<!s_TQk1HTfd@nfRDHt07($9H^eYAZPSANx4C)K&{=;B(=0V0da9dy_CQLBFOpWWWibkZ5Y~0!V`l8q%g5cam#U)DqgzT7|$t;0T0^LpQj@0(VAHlkghn;S=GeY2aJRU&a+QCTqzRH7o==q7h+h*il-<D7Eh5(qI?9LCv!Q=F47MoSB@%+5J`{P-|0kxe*4*$+03XG}$>$3K-<eo?STy9lwVNnU6b)I5a4ORL1BN$CEG!#fcnp@)`5d$8j{Lj@|Q)E8o-M8v3^E|H^5R4&@|JYeRZ|U~$WJs_yo_E?B5@hv1$ncI=x0jwi|4UTUWY3_m@!mx~8Jm3}9Zn^cq`Nx>%xx2TB>e&S8OZz|v1&JP(xy5MUe)VPJ%*OiZ7+>}Fb_*uZGxPu7zxaP<;S3(W*G<XesE(RfTfd~UGh{6q<ecy7erYpBL*y2N(2_e3&i)FvxC+LSbCthttpvzq{uzLypQ27M&RP^NvBk-M9Aet<wwILh6j=o1O;^U>W68m}l*D2Ngt%Y(<mzs(y<nnX$^~A?Ky{xH`9m^}@Fo@-4-+^x_e_Z)2bY%B$DCc!L@gzf`*8bqkU|eINuLg2vSzd!HBK9r0DS=uW68mJ(&u-^i*pCOfPB!ra$J@@YZ1yof&J&!@k1bYQRJQfyIIbGWypSKn1257K`g~VSaug&`SDqXc@A){`uF^K1_;PK?W*_^@F6xIpU&n=ZJs&G++!aP>xTldEQNZiKTn*w@(V0(t-S79K0bgwKH8J2veZD1JECz!<?mai?tA0&OZX>8K%lXFW%e5i;D%8q8bz{FP*OO3!6=&>2UEb%*xjV7%Tf!Uk9pU1(Ys$yT-F?0pZ0pONH+%k~T+hV%eRGrVCqAAmS^vnb_RwF0HVNyZ*mnngIh`F^2%H>>zFeDv$E@G?6Tg@of2hF+{3!7q+~EeFB<r7^4>6(iHR)T6iLcA?54P@NAC&ZQZ3w!3{?azS+kgIvP@8VxYDgSUQnQWmyeH@136+m=2h_vu#K)@uXQsR4?#(_n<;tJy`F7$vn|&Vp_`{d&A8t<3^F`w0;*zS^<m0EZh4kgx5S+!j;ak$jMG~&x^9Qa!+1AD1AFm|2GZjv2-S8v1T+?N8w^TuUew6tBW%yN|_@b}=t%Y*(V_g0Mxqk=_C52?eZwpob=`y~F<Ze+(e26pSadtgcv}$dL^n2%j!>@VU`0xj!<GNy1|Aph!m!|=H5PN=2ZI$Mt3J0s_>mr^y0r7~}=hJ?_k(_^MEVlR@ecJPBG)`3~tljUcx&LtGsj*T3m2U{SY%d}*X!7E<Az+6azSHv?i4To;>_hy4wJ%h<%GU(?7~BN?zN&W|xw@|3FDf7By2~N3ZGFAxdl&Nc4Zo~>*%j31bLGd?xNw)GZ{tc2Idz1~UOTlmMEP<3?+Iwrlz(cg&u}nNRz8VuGdY)sivH^l=l)wAwJnZXsU7>4Y<X<-&%;R^^l_{R$`a-ivi?8K`}_vPpA9Hjs`V2+e@cgf>~I<SZ}=7t^g~7Hk#Y1*tODTSC%)`Wl)ks&JJN?3e?e}ohF7@^EorsqSB0AK;PiY)j^?5t_O<^eUL??fxI~T>QaMkdpyA%R{oO-qZAk3P#YGl;=_sB_HQ*;Be%RLc`?4X!HM=6}i+`|ygibZ_Rn1pWD~vDhCq4UMECy<3MZZtfvU98Fleii}KMCE0TD%5114(>(0UzrKRsU@D>#@(a`lUf155j;i6X5|Lt0?BO@Cy7|C=WMWtfGI+N~~}3arz03R8S{<Di<=<BU#asWS*2RmzfOsxHjbCJ`Ro!_zw6}z4|YieuCq<8@`-Y?=-@mFXxFF7xnecel=3x&>Zy5me=#+=`R$gKTN6oPc5IpjsWyo&v%K98TuyQP`<ydFQo5H4f;e*(Td~0#HZ-X{1+EP`MC2aUb8}U<IZ`giURB{;QfBQHpQ3giAA3;SEaf_llx_a$vW}G_cd&T@tT)AePVY<m&;=!3xOPL4r6~Q9yK=uwvJO#{XU<nwJ8l>?}!0k)~4Xs<$f8#W?#m-xXp)Jb%%>e*161iL=gMdW?#o1ovnUa`c`vW->J*hDI7Qb?f2CV9_Xu8zvyGDBKv<fW)KXF^U`D!ovq#DeTz5xhEi~%l26o1f!>H;GVQ?II!j8<t$|ncCbqM|DfUS}=~kZ#K`!hMjQGWW-DZ}Q+M~z}F6dumc)+|=m*r*bzoa&2GcVow`7TX-R|{G$V_D0)I`RH8I-lQF|1y@fysQ4Dms4HE@X+Nv#H9*A>fQC7OZxA8c<8c5BQEvru4Z`XhciUr{%HM({Am4v{G)vcPsoj^Ok8XOc~qo{WX~~fg}NNX!M)iR)SegehBBB<3wbjDxfKeubdkC8TzQW>ZV=BTxg8`;#xhPJrIWHl15$LjV+B)`mpNGw`ydj63%UZ41cW|`4{hOwul5`R->gdCQ@+|XIQFr-AlUG`(%-AOcX_#;?)1Jf)2XEH^8Cq`fqvIoTht3{K3x!HtwG8K2z_i@$7SbMlVg_{$^o|Jj@om~5w58=4TGbhiMrg^TisAbjXmK8BBttAG<{lot~^nV9;vy9ymZz(=Z%@9l0MY+_kTwx6{pj()><cvYj}qRLt|Ahjef<@qz}2cjy<GuQmyQ4!7-;$_BhB?n3JMh_mkXE2I~yRrvavjxU2%QvD)<bMD4d9sS)t=6M~QFq>wJZCH-)mHplk1=5uAd!vU+Znwx@*(JmHyzTCk$@ztJV5n+k%gD=<p#5Z)2%g1G6kKH1;Nftx@*uh7Rp<gar?pTVDbea46zN2fejMFOmhFmPHaaxDOWgdK6`AyleW%PWt<~))&l97I(e52oI5q50AljJ64j6QLjc>4kH4|{3fwi@CXAz9z|2}hr~WD<QjmSMAFgp!kR{Bg@3@T)Rc$n<=<=AYt-i0LN2TK5y*P)2Sau*rvO<n8fCrpXb=pYMVYdRqA!*J%;`iPlL2w+a&^$EI0VI|b!0_G@z0{dT^tx<W$m<+_{rhB9jV1RU5B^5#zrE>xGa^zlb#h-JFG0Oc>A_(rOTS!HMOq#?Vd;rl;lcB>6ym*ut=avt}9FZW!KJ8G$b{L!fA&-MAH^r5(N8fK)=_m28_Lze<vfAFL{`d&C(+`lM@H)SU0-^|_Bs=`;}i7%%fZush6MjQSk0=JUDbvN-1Wz>cXr#Aa6F!sK@l+k!GO%k8FQMyPL8`b7wBU0txEoKk3YPxGzVxP(3i9sK4R#c4rL+HzOKXjAtVkLnq2XY!AEx2wbM;Bkm+j&WU417lPY>}+itJPL5QrADpXD3>exppb>1GRo>(0BTLx2V?r#5a_QeeA6QA6E{5&qOC84~@3o?)l^3X9znTfnTe&JYx;-uu~@aLbrt*W*MsddC6w2iLdt7z>OZTM<F0(JQQ->Pkciewc*5q@<Zv%+{Gd78=9f?N$lqmpMqcZ$v*f$"
    "@Y^XWeOE0jVq1Ku4RNuRhaCcC2i{Sw`=OhB$Fp$1HBo?ab&PyUtKZ;l_#V_h`C;(gm3p1F-pJvGm-r}jj}7<v<^_Bo{nI#Ti~i@g_}Jk9K3v?QKwa=3((0pLWxyX#L3#6(UyObD{?lp7Z9~<+xRi4n-wfn{I5dZ4%P+?3ZZxskKZ5(cIR)lv$3`Babd*nR_=mYK{*IAiv)j&qUx;@}x3h~gX^q<@)&6)Ef4}l&=Ro4)j!xi1<y<y{*w1YCEv|eY{OR;VDf+T62v<{su`LE)C&f;)ozWJbD^n8t>puEL)&5?{$Hhh-Znja@!=hUEqi!fO;2(~dTvX<Qe=w!_R>SN0CX2)>RGxxVa%8HPMdWjjcoth1zHD=`EBeuGeB7i|`fizlFV}yl8_Ep$%edd1n$VQ_ZT0@Kf8j^EuZyAIA2|OQb))ZqAH{xdvv2x+eiEnp_9grb*|jkh3x@)>^XZ09MNzH$iEk*Q{5k1!alDtp#Ftk*HTxm~HOZ5{`N+b32s_98%|1zdO}wJk{S*g$Tt2qOalgAbL5uzT_@z=_ua{84VTBUDov&^9MEa&n;v32+zm4M`Yuq`xc|uwClIfb$H^CR;Uu_Zl{=JL%p<MSv;v2feK8B?09uCm!1LDprNY`|6dPRsuoRmc_>^ssYgMKTb_^F+5Z{F*C#}(yv*7~J=TyKo~X~s8{QGQk4OUcD<OZJWvR5dZ44)}7<u>s!<)w-YfhBBmpzAK`hf3<x;(SR@8|4qKCS^9h-@5CYGfaSaG>zn+t>akZFO{&c3>iVEId>+T21HNh>NpeG(Eq>;z`@k;l$DOIk4Q0?*D-$#|IFh;QG`!E}>W)4a@Wa@reSSW7)qP-Y;^WSEe!PiY&)33a6osiB%94;pllN-5dS4D2#l9!=zX3m<FrM5{2K~6(8i$KWp>VanDU)u@{{uM%1P8qZS3btP6;)X!H<a;{+o#07eYL(Ww=R$5<W(Z~9FyB+NxuPqsU-ct>V`5aA{qY(h}!e|s=N3^;>-Cb>XyA5zKST58_J*`*9f-sufBh_cfSU?eP}$SqKP%p?Hdy5yP-_-u;m_{SKmK5u)r?a=}8mo1O7k8{y*Ooivl;BX`heu)zC6=lgV}8awA9)A?ONmOz?bUp7z!uNSRw+6XvOC%9~0tv84MI2z^S-tB{YmDf%j@taV$9ZdeNRAZYW6<rROG>(1eDC8FQ*is?nX4N=5jPmQ)+M;{r%nc+q1P4GPA0+0|;&(Fc>3@8tVY0X{s3k99IopVOo9@5EpkfD_CtE6_7%3cQi?sPFn3SK71-?ZAU&Q6k|BRZn_x^CnOhtG}k@-m-nri{G*KvB=~shz9R@0z(ii`B0AZCr#{G^OvSW50kt<KZy;9nx1rr&Uk+?mjz1HSU35ERSb!mud9N`!cyhZ!XrAZ!dSct-78m7LL3z#>>9Hzjf3Yx9=%tvgL<Ps3LyQ%ug(~n%UQ})`A=e{5^a)_RHYEf_?^kn}gqUrO#Z?&ZM+ux0K#hQ9kj&_xELrhdSLl9RJvF*Bg4FQ2CcE0KeHis_(PURKRZrsw5v|d9Pcm=0AjCdXd#UjqmjmA9rnjWhak@4dVNUxemVi{><|#W{Rv3BTa1ZNAVItpGY6qk{jUroeuhT!8SE6{d3H-;iG5EUVMdrirIXk?&j~s-AR-WsPdOx_~WZP`9i-BZ)^`y&n<#~gqT?pl=ISOq4cfgZT%+rw!8QmB;alUep2K=b?h;}Rd=&ZujQfN)OaoNSFk!cIm+jbmcTzE{XqFmw`fh{jD@V`gTD(vy?BEUNo0|&b=xOR^JJ;t*O$RR?EbgcsCT#P_xbvCak<W1v&E&~0>7U4tFH3f;0Ne8a3+iNJ8tRy)3_Mm1@L!e@=y;NMWg7mOi_dLFQEKo`+bW3-Q>Ro)VpE8XS<3kX*19nmNoE&@&)<=&wpb#Z=Xef1$`Gg;_M-<OAPQ!ggsArIhz^Vhkh>SLt)qWBAD!CzTYS4Tg3JmH?>ZmpERYJ0*$}F=zafnEDDW1y!9sd%jjc@E`2C@550kVIdJKZk4xY1Gw4q-^v4rF1OBc(+{Qbr`8&b?&NhB7=WHB*5ubnb>o4-=_rVt}@C~_!*B&DOm6(%n;4CJOdF7FwZyOl{Y6VvB`EdOkg+4#)XXtlw*}~@W`;n0qFE0NzuN0Sm?4hf7xEEsi*P#5FL{t9X5xo_VPboj0@$%Rn<_v2-V=l)&mp;^gxtwihC%EHhAQ|2T{uw)KZ2tZPZ_cpE_k-B4B)(3G@*&b}`s72n`Ggz$>{QM$Pi9!BBkJIv@{8x!*H`^e5A>HKy~&F~8vMgyibb2hf4{#64tnBOsF$xb`+QcDehNY$^xIHC^=dg4N8CAs7#TQ1qOJU-e*@>1YQ2Vg7=E?s{L`wde5il-aE(j9wc%rX<P)g>SquFN`mE|}HSkTk#dj9*_}j6sD?jY(@42{7eC4~iHYZ=Laxa(ow537$FQxG|2QH^rSN8ik<u|wSiG2}YYr1mezi3eJMow($w;`~O{WP?{J_Odf)@{M{55=`Wpd?7YM9Vbsp*{k?<4V6c==UB^Z1qVO3cz8UbY)`pui}r0h5CY6TyCuUX%fkaXI3-7sj(PjgFkN8Lo=|%hF>7Mfj*vpsDHQjpWep5y!-oIVC1))WPG?0*OE)unvI2p`e`e^X&%I*14Gt)8~^eil}q^j-{zv7An(w>KxAFsF5`VSeDjCpv+NHujGx->_K3G#%!l~*-45k%yXe1W-}O|Y^dt7)(W6|*K`RriMa*-E>9l;S1NjgnKatt>Kj5#fp1MBN&ihn^Yn|0*q>Ck7?Gn=NVnYj3G<3w0a6?F5hbk2Z7u_^)(tsw+=?V$;CC|`&%<VnB;S<Zb`&-ux=XTlIkLSn!=BVGEbG@KaqHZx`+f-|Mcj=l}?$A!RGpp0O=N{%0UA<6&c#qg=$G4a3HSZx8TFhMp7sfu9VVQA%qSKi!8d{Vqe#rH0yq7$@Qzc~-Nl9amr!{Crp((wq#S7_T_FLDOcaELQPXEPN^V83s{r{TiGiY7y3M3f*VV$~uhc-Li#|^F4bZvkCTe@AL(zkv4P@fNJMkbR<p}#U*%&;Q(Rh~s3-bwnFM(ZQWuM|4q8@ry_{Xg6~c5ZYy9NYio%-P>O<H7My5kF-YQ;hhw&Is?YCSQHLsMWfp;CtWKpZHfj-)8-OLwBap=PPbehmfcEv6?p`eP~Y8Y3a8|DBh3CFWTT|jr=ptpWM3ddq18!A9~l!c;jb0)vcJaODP>EgrqgjS(UH4wpM+M5Z|ll<X@%GhoooFZ#8ryqkIm&kt@O%mp;4`BuU^`X?up+=o@y&uYm7f`@TEfM_Q@BxX}fF;%w~03x=hi1z(pwfq;+LuC0^*dBYbqj}7?n5w*@rpnQ|zJ=CQSNm7x#zp2eVJ*0exgRhUd*A{cHEZ0)`F)}*iwMWp$MMLm`O>#KW^Wa0`CjC$g4#SZpA4~g>diEIjhZk#2)__8=%Tm7Xq2Gy=Z^XVy;ER-s{@#xEw@;@k>iZKv%Io9qwWjt{pRc9J7}-73bYDY%q6@wWe#O@9#1AlhvF|3zhjWkqkv90p@cWlz-$&n@DjInH4L$KI`U{2?>;d0T;cdu$(<Z@uo{bZyKJ>{3#Z8fR&$I{*p($U_N<Rd@q;(e2uMpcJQ#$$3"
    "6Mnhu@Wh`+-&a1aPR5B6@YSLG7k>e7M<RXpyiv6GEJF@7ocK2Qo_EuZ$3Iz*{aNK}(w~w3tJ3dEzX)fA%!5DU!>Pyb|46$g*bMqy`C5eE|G%cJfci$U__5yiXB_<e8u;l_>>oZg&YIq>KQ;VQ?Hc+w&a}TP$HAn}o|b-za9+`%m<8C#*@o88$-QqR{tAA7^mn6Q&lnJQz~%jeR1xBHqgeS^HHv-e8O1{WG4u`T7s+Fdaq4=v+%{5NYoR~3vbyA=Z*|arL6(1$90H$f5tP4qVrMic%=h}}WBKn2@Lx{++H;Vbp?@S@g!tSH?GL$?xcn>MBIBMeWcjnWrE|O`Ft$?KaDNkUxWk8R=1X69OB^eV&?asJDjjxe!HfO#q2sM|n=F)mcXg=~7+Hq?;h<R5L%k&0n|u@etS)`svzVv3G8Z9ay5C<$pK|FlkMLkO$HHH2xGI3(&(Tj|)FW>=Co?7)&BVS9QM{ZZ$+q}}>;gaQ<GsDXPsooC_#EnA%AwYle#eJ=gh2hvHv6{pPqG@1ee;dPH{~p53TYc{Vg0Xs?4!y<b(Y1%%wQhfwh3P5(Eezi^eK;hLpw%2<?r+0`s??rQ0J-v@0kqx0n`#Hxw9}wKhyJZSS-&HpSl<Fq5ai7Xf<tJ^GTPZuhRkFw}%rSdqg~6MUzGjeIK&eX*mSvqo0F!Qa<hZ@X|DOZ`!^K7UB;ZZ#LxGju(<HPFWx{vf#IBgt8r$yV&1u<7!;iIK?ga%<;@r7UA8n1p8h}jpmESI^Mh748X@#UnDe_@P;DbYwj)E`o(|}wJTIa`gRKIPax$4WR=hAbNJ`d=ENwI-kdp1ZJo7yp<x<zt8Tg_LcfAx6?!#ubk(iUwD2nYt9y9ySkjNk*S611hW@_%3uJCX<sWTsK>tyX{HRBGIP{lie*6a%!j5LdRs(0D6RfRvmyS=Fbl$McW*};-(c04Sz&Jd2GWve;#%S(1t2LNeNMG+R3aeq6A1L1Zf4=3<FFn%yv)o5TBp&$Auhm~a;LqmAqs6vad$q83J}g=%%k!Ul^i$Qh_4T#2<%nAqe^D6WSJqBE`*MK}m77&>GPC=5_LpxP$v3ODkt~DkVdD5?de7{89>~{+%SQ|Kk>h96W90VP^!^ja_h!?h?&RLl6DM9W58OC&_QB)FZfV_m=eOZYJ@~!PPydg%YqN#wnaRiV?evW&a&J9QK0bEtL-%&8v-FyouV%k9p3d%@+`G5><TWQw%#4#Wd&n6+`P}Y$_LqNN`n$61)Ac7huRof}qhA}@^Ta3}dG1Ua+RoXuc4B&OmT0j*I=(jZ=7aV6jjda6#-{z@-<p1I_ip(9^zn(K<+tF|78b|(v3;3)TQ{FU|J;V}jy^l1)q?z9;~wy}dNz|G=#OQ0eEQR`d9VNLRDPC>qyL&gpU$DLx6kRP7WSIY9iCQx)}EO8&4V?%zjmuUsXzbGugqNg(^*2h?!?jYPfb^6&}X&TYHjFDyQR&1HQ<x!?7iK+d)NHkCuW8S8Tp-u?-`%WYPHeK{n8)L?s)Pj_y<#a+AjD{-1S;U`&!{l`U#SreRy;xZH!Le^+fC!!MAAb-q=q~|6f+-K$Z;cB@<`I5ALkal;0ZnXmz&Q8ag{WdE?AiXWo1uo&6wu|D7}W<r8<gB>&d^2g+06oBBCof$wK`eC6nO(YI=RJYRkKz2NggtLKk_|8(r9CT8rtJ8G?)Z{6r_z)jZnlJVEZ59-a>Z$I7|dUJNN1Ah2m;@>#4{_;5Sj-G4#lQZ)Bm+<?Sv%_CMYI}3Dsl9Gl`Vb-Vax?ayOIzT-5c>xvX7YQlY1V%J=A<UGh&Ds$iu89jXLtyHvo+iu`px+JKOFndP0WnW6et-!cQiloZF&B4=ohlX%SQ{|>#5WpH$R?tzm_XsN4#=#=P=RVdgw%B+B`9RSMZQHJ!hIFdm_wVdqbz*?f?GZ?{&w2bNpbM2b>rAaI=+JJ!8*K(r_*0Q{X=&PVStUIFa2oGDMF4%}8P5+gSdUpMx)TG~0QdW%iui1wPM}_qyJ9n%K^##z$SasHX3l!I^eh8qd7b2<`c~ebRq?ybR^PJbIQBK8<(k9Lmp5jzD|I4}uS`dTOS50+Lapoqc<xFnJuWe+K@OHADIn$7wqMW`4Zj^7Pn^;Cs`FKLN*oI`L&>aZR6}#$_gS&zbRZel~5RUw&eu-=9q9&<}i1#Zt#e?lHj@Lua81_1}^{=gi+WKVq5HAXx1LCfPSKw$k+@=`&CF%#t<#fq7pJp}NVi!-g-n*rY+|kC~0r#k<c3#44`gVwLL_=Wxb&uzFgr^-tRvx=;;07&Lk5i^WqLelpcH39c^E%*X#&yWnKe{)gXxpSKsbyvd(!)9cr3MYW4g(|8BlSZ<y6GPb3ocuSc159@K`x^QZ9f%$<3>n^t2-Nh50zj`dAw?d=D{&L|kANNKG-ip@O*}P14&vU;dZ><>-))c;36M^Mgbe>R0ydWne1w?lpyaTZlFtH{=8tCM1?#z=lD0g(#GqjKjjz4^I^N;Pxp1n7>cl2|)u@+75Ig|AY_ui7Bq`fzHWA>Ev;hC-;WLSfgrO$;6udNAJ2jA%mylYcyp6HHv1t;WLc=Ko6Gd*x3>6=3N+OqVyp$m#j!EsNPb@1P!>Aj=%0{FSY8R8Z1z2zq<X}y$wAP4@0=g`-gtA`oLE61hZ5zUZ^y7EOAh-J~8CypadyG*#Y?xJ56p#x6>-x3Y!(++%T2EK`Rf5IOTnI!q_Vh#Lb1=6C~?3;z~=kI+V`lqLVXQy$PcbcMgoDri4e*K{IyWLjE+U>e$HaS`L$uc}v=GDC~^?H+2?*>REYyOmNwq4xiK%WDj&a<ZUeZyj1uYx};GU?^Btyaz$J)W2T?`F^4x<9y%lI9B;={IYlThBnInK9^`fLxxCZgcS!y*5`vAG6P8zQX<ZhHpA;xrE=%ZPwz3&7^NL<wGWpeqfYn*DK)<lT7$|)13^UF@1pu@a^om+xE}gTmwJ#WgY$cSJ2O)-;U7Ny3MzWI-R552hhj<qjk?$8$ydyv<<BR`fbm&=_2|8U6Q^j@38@XMO*Po_(Lb-g?#qSdkfH*z7XK|FJ#Z%+?=t%e>wF^$~e3vR-ag@=kWL&)C(L@AlhQ{%_83V-8-WECSUOaHR5J^w9Q^G7s0Q)X<L)Nuj$e+p|7vLV%TKGlRv=E=ChC1vgWCUm&@qqv*&K~p1!e0TBlepWe^?wZoPo>K8spM`EAcv{v*w$nn$Se)ow{1eO>=v-u7+1;S%L*xK9Q8*s=9?2K)g1K>81i<g;a(yU`_uGM0bv$2_vXHPUifZa71<7JGu$@A7pHe)l;?l)-nwXC8CAP0^imS#`P3XXkQ7@ExI}zbclcFV2G>DE}nT>s|?enB*7X8*`eOfEK&lx-OmX`E5c+ZUMi>zDtik8kjElizjhRUHMSOKtT{I3wVF0F301KOC~-2xk52tE<0i3i}SI+fc}!v@0SSmL&wt_CA@3b;ymNw-I2eKbeGm6GBi>^pGNfc)uL0w<3F<Dn{GvGHJ4Wegk@HB8F%t?<a(rBIhXfsM>IBkYf1Vc_=~yKhV(1&<C1saL|=p2W+~^?T<pk2pGw~%POaAD>&xKF?Zize9QBBlvgK?Zhbrcz?`qP=^S=<q{z;?*{1IN#r*-1+wbyeitxf(EVQnaUM|faB"
    "9UzXx^$)3Jp-79sril;dKlV?d|H^7z`o8>eNnh@MqP?E$EV`A%uUEkj2wkM$dpP7|myXQi7_<ducD%4hgm~%q%D=YMtADyLuh!<F=nIbJKe!x!#HYt^;DYpgIP68-u5byCI`}2*sC#4{NBto<@xec&{Eh1${6+Aav5%KN!5^3I;GiioVzUhT#dt!A^eNZDU-u4kyNLb@w7)XkBH3|!f)~N}^rZene~HQZAN*>BRUg40l}q~>CVhXZ=QH#n1f}5fH6Flcf%-Sq3%SP2U8vn?i<@!%Ux|He|2jVSSoIV9QM`n15SC$2_!&JHIL~kR@Iu|y>yXhv%jbi?*5QdCWXo$U@L3DmKfNy7KZbteB)0$HyAd{h1b>t+>8H}{E55-BLhzoiiMCi0ivoOT|NWu{7dcPD)F5Y_s(D7Q{Xfr%C7}IV6er1=I4^x@`f(k53zxK9(uXK1#{y?{!zb{zOAvRs)Dzs{6$0^3FD?(#rU~H+#6OOVf6n8Ib*TTl!XW3BKP7LMr;D1WUxu#<UeJ8A+2@xS_*`yD=R!RQmz_nDDfmGK`_pv1K@Z3H4}2Pe-w6%!82pW|x+M+QOhUct>6a4`C;O8a@mANDSZs3HYf&z@cX4Ese~E)e-Jz?RTXRYOQk|*Xyu9}<U7@dE<|-#~nVHm;&f33R|8n2gyh5Kfe#pJfSLoCEe}w(NEHI%J(<@}1m*|rF7-y%%!V>(pDum6To!0`wssU8-OT@Sv;<u7%6tw{UTbZ{lH*Xt({)%2*(w3?#!hLMXEs-N~pY_$xFQ%8d>H1^Cxa03qt?4tD`9`2YEDLc-iOu2ur+CXP@QY*x{6+V$uY<qHFy16ZTz8E7K-5FlJs<mybyBd%5Nv%O^3Jkt*m_Z~F4o#rsF2Sud7>5jql>v^?zF;kMi0iwFMtn$Vr1AFw;&01E9MgVmXLl4k|>L|y};K^>EpyV!wQSI|0ruj`l3jDF)ws@QA5nH319j-z1nW0Up>FXg^2yT-pVd>(S0s3v0DOt10rO|eYk)m$c1Bqe#LYle$Y$MHafJ`@oh*sPBLQOg?&Y(62!T>%TDP!YsdcF;zHw;eyY)EEL3q|)~J}q4Xsuif&#s|+~qBy>Q%Pq?d)=Ac{NihC4P~F=E(}}1Qvr3u4EDTWRNVQZ)hF<C~bB)JX<$npB0TFG2pD7WIC%YVb!KB)msbj_fxFF7Bv1yWE({T{N@sEdAio=@MLBj%l~#Z-{Gs7Qib_rvSX$|0(P=Uo4(2FHC{CF7GgF_eE(6_T;WCd#z5L-HNaiOT9UoW8c@WP&ua7V_j$HJ!KaDuM!3I#^pk>J{8TC5<t$?cW}tkc`E0%jfstOX*KuY~Nj5_0>(uift-F|(l2Xstqaqv+x_DZgUaBq`aQqMV`SY4Uzf{cJ-E|`kqM1Q|sg!Sd^f}$P!o=s)Fj&oFr&b#-_!Zd*CH`vNbzB1n^Qmk57@Awr-4UFRRrI0coxGbbOaB!*57FE_#2rvxjG|t^;2i(!^GR{8bf_KCknvJU`3~g-{5txl;LPKf$0_jrK5li2J}*n(5+w*<dVZ%f;5+_+Zx8r)&y^<TBHSFNXh>fZwZvaoeHDGVfvfZ(TerIn+*;Bn0r-dI<`WgeGQl@rB|4n{_Wa%5X8-Xg41L{Z_9A4Ti>^Q5%PQNGGwqd6MGJhmlswjkM6H5@{djrz{5g3iXw8R){;($}P#Yz^#7^qUug%}RIOvl=`Q=9;!d}(3_l=4kDZka-@FAVS$qu;GEcOqB??6bYaqy4G(A+K+b<p8@YryqK=kJD6h`zf1<{|I!?GpID168-6oHqGjMu)RPiX|)doBh6vE1%>HTlDE1Nqj1OyiYW#OcnK0a0FES1HMq#pQ?Z6DG&V06!V!s1v%*y#r~+lj2d@6w9VL;6O9b`@aQjkB}?{^GcWe<ZoUo~8Ln<Hv^X(y#4CD36j?*)5b>g~zJEj2znbuUXP)`gpMr}DqH3rSN?VS9Ia5*RAJX*1uS5M~2^sy;4S!z4<sZ!L`PSSkdOa$#dZg3yeSTfFKY0CF^SB<Rq}MnE<qMm?Kl)?Cc2fR2aQ(BBRQkTTgn?`seQs)RgC9X944;Mce3L=b8kC^@)wN~xS5*0{21bQ;=OOM7bc0G?gOpITHlKf$G1%(*XQJcNdHQXN^<UM;r7ci`@%VF`NM<!73QvHX$k2Ean?s%l*@g=-w}yT<Dc?qX<D0$&9t!N1@~_FyQ<+kJlLt^}Lk;VHH-P31{|(w74U*fCn0PPGfI?2#=a+E99QX{nCd+?kv+oRq^ILscjXL6a=~p?le_Ehn`v+N*UXlNXd+Xr+NlZ6{dLL3MF;9BF1x=(0v53xEbLcN$*tfUw<$hIAjFeyF(EdX_1?_(w;v^mK$!kTpsYRfC-K}i)g}MivP6hgWvv2hUa@+ZG4^opUzs=1EeJ2FpQa;1`%RnS<OCRgP0sn5?eSTH?4fGFh^82b9e>*>(zb|j{!$iOWL++sfzN!4}v)+yJhn?DsSpMJ=1pl!M``&i`z{MB_n%q+guknlJk;a8~P`Olh$;Exmx7Cc2OU)}WE|eQzosSPSPV2v0KE$7w<BLlrh8Ngz@luJc2J!dh%;<Tyd;<B$#eFZH9PrNkOD^+={Od=WO=|z$&6pAaR)~<3HYym>9`V@{#DpvDdIQ2`$P6LMv&oUUx@VC*4Rvu|_!MvORXXB9zH8x3Q{g%U8de{&3uvyn38x9F{V5$9=U3Uc&OV+Q>)g3(^2lhL>GV{lR4Bahli!8duN)RDQx3ER5rsHH*CEVdC)Z<tVexcR)O!BH92Z_$7wCsNMCG19zX|~m_%-1{!|H2+^x-o>gQf}ePqIHc(D<YMFHZjI<dN$?we!i^%=JSLKm3NTk51>yv$F@s#|7S_OZb6_e&ghNpvS)Giq?jYJ*;I6y3Pwo*e%h4e_8=JK))`0o1H}eIlbyhUr<qp_QU}H_rD2#WrAG$vm<W(>0PM<XCcP?`qLvHpKVQ!kNc*nH=02O0&TtCFl*8$ba}N44~Pbpzp}Q{@yjJ0LPK6M^deneUiW;x&O;w(<Tit%ZunZrPTtV+J^;RN)m!aq2x04t`OWuM`Q%UkfZTDjR{iv;UFnC<4l%y}rGNLvtcN}vqlRlk+G#)oW762?tIck6!|(Vj-U<YQ=tFv1glrvs=2oQd1|>M_S|t4=9{75_+OB?E*Y)g<Os4AXzkMA2+EdTIKVA53c-Ph+fB22iotT>PA-OO~1=3DK*FqDDnDo8Xs;_PMO}^@_N6<J+pI~nZFc27(&_4x<l9BkX^x0f>vH5Ki{A+aWk=OPU^r?2D`X5Ff{?~B+*)1P_V%D92@6TSv9SIFvHw`T`XlO2(u`keH0l$>^I4zqSrXTwdob5vYBq^FDV;OS8<B$m-MxV}!ZgbvXjjY+K{`$XAJ|hdwXJ%%H-`F*hy8V~JGxGR@Uy}C`(GAS}zJ0@z(~$lO`b~&(ZGk?d#3kvMAS;JN0sIOCXXw8QVQSG>U0Y%e$V8WU?6<%_Nv;_>^XujPaHZdLbB0u_=wpZKE#H_vb4H&3Exv%)CVs0mPY#Q9<y(+GXd+~ys7c>8ao-a3OAy$st}WI#{H55>qMt{9axyns{oM80hwsl4lDh5C^y~)@_I$>5_6i<<$no0BhY~2(+cof)(f0!1jL`Rq"
    "Q>0xy{{Da;KDJn|Lnh3X?`qxSMGF3V&mQ{rB={3^3v=4ZOjd4IlgiT+)ISbfe<gUm^69)mU%zXq7W-B3=g{Y|&jh4KA|m=}f&Q{@(kS++Zv=OD+jYo<xu5urB8~S3o7__GX5*PUA~N6z;PGd#um$PUB|QJl#TxjSWgp>3aD-iM$B5;>$WDtUe5Mr+zB>OUD3<=+-Nm}^#QtKnvj~2uCRT0rlUpE*(A3rWrvYmibnbBMcNg1m{-d7Xfwz_Q4^&jAg|@ujUGX;g9q^|xDMi241V6da>zx;Ae{=!y7F>T&^+0aeJ{0?65o=$8KF)K1`qw9zsB!(2DC$+Q9<7Q6V#MWN`h2wpnK;zR;J1Xg$_m;gXT|%3MR5I>DmsO<Y<|N(-3t4CU%+LpNxuOVp(_r9KZpM7c>O0nFU5XSxU0-2m*H!HNs7gyj{Pou{wd8r;?c$00$Io7?^`4&D8Cj!MO?9M@Llld^;0-BjJ|`uXJh^6O_5cIqWnwySVAk6lF9~XtAoCpk`A?RyR`syor;EoiaP$X$4*Ab&>o-<^?&TUa(h{<|KU&Kvi)XYn;U*@Zo_Z2=4#74z8y(PwLj?d@j#AXO!;)dgx4$I>iIYXHN|}GvV3U&q5A9jQ2zuyzuOj_<=D6I`olRB(Ej=AJ{uv{wD9@?Uv6RrKJ_mh5Bf46=s^6{^F^QE?6yQR-VMq!g{*%u5AlV1A;drJNE4p&G27IM0e+}_^Rj$g0T~Z2(Pk6cpAFwz@dSx`)NvO!L*DJ9NCLGhl;y#dhU;yVulIaE_PxsvM0?q&>=ucaL{K?HVrrXgY|FxY!`~)5Gs%_vKcdG!b>I3Y?ia~F$wzT=;*E2e4`i2v;#A3b@r8#E&79l2I63W1bTvMgdaQQm&ec*eSf3kx_WHX{y!h%3hg#10^B?`U?az-Kiq4KtboV!QPCvHdFLy`3ba3^C+R9?9{dYU3uYbGPo?Du;%!7eFTUg%t!sIVc9%HSuhraZypXlx?KRfck_diy!{Ymek$?<PYXFhP^#Pq?*$@HG5?>{s%JO1GKNwRk@9s9=gSKZXk6E7Y7>a*93p1AI(Pdt;_z3T%|?|$^wbN^{Z8#+5ayLbQS3HZdL|LflDO$XaI)aacD52nE1d+^+3`nUGHbTIq+EIcFs$VVoRr4BxL=!?JlE5G~vhhKc<f#I**{!34Pkw6akt#sxC&+a@1e@gF}Is1v7$HpHV`z+bDcZhs#`YGw(^H<lW?>_P3PwUsGcjL~*+9$t!|9kx9A)+0-elq`!7pC{_OpU&9XHoiN%D?A(H2v_NFCE--Z1(z{=-+cJ^}bs^apyl@Kk)p&c>cr>$de-@yS_*~>Hp%lb{<v!?62&2eBaspON6ex#TMqDTDkM1($_~%y!f}N>$B1)zx5ZVauX*YvP{v*{NKDVJ$X%vy!h|4?Hg9;owvP}`snof-h0l`^ryg|aA&ViKlAEu{NC(r>ivKBD|haD=Ik5eV>1ts6HjC(ZuVSfd_JxJ-ZytlS0|^^d!9J<Ek?bw`7e;v-aFD?OF#AOonMu{c4FoWOZtz+K5psbj}8%fmfke>YkYcgbeMGhpxFM)XIJk0xrg5R>Qm3|y=ShaH(vywMDHD5e(5)kfd8J<x8Aew=|>)XbIctFKY!g#<BiGj1@M1wM^K&8(|eu*U#lLK{&ly*`G5BPPs#H?Iy%E=M~~<C#QS)d+KIIxl6nx1_pkZqTFZYxI?o+!|K(@soev*mPdx?azu8UymIeP~%)WPc;-!!6Ir_oWPaOPKP7BI^^2!*rUQdpUU+<6O`JdkT>;KD6w{?($|M)j|R>5}({nqa9&ZQrdK9qkw8}QluF>4~8XO-4|9KJs}Nbk&l<K;?={GImVbN9^t@1LRXZ~uGg7rn{!FYGl-=i&UPCtmvKp2l0Ly=T6e-uI>QAJ2fVJvp-f>07~n_#4wZzxlK1Yw10orpI?yYs0v?8{IYHrFTAi=Q+^4tlGb1m?YmnO(^*6t?S;C|HjPD8cFSb(Iu(>@)?pMsnl1Wf@gU*r^ohED5A5^f`1=LAB3dq_{hF5bg~ipnNsNA>`hKS_{O=N-@NODE3dygJ)UjWhO_AB(_Z?kJwK<^-ud^m|1w0<5A4m2o|p!IXzwWc&&K`?A>W%!kMDVjklEQ2GZQa;2>o$*clqi)z38Dd`OwVL_x>om>=q|WX_L|8`HA}XrO%m{KK$&R4=Z0~Z9SjKTa>0Jx;cIH_|A2reP<{5A6*I1e>lKy`<CwQIY~%m*7qk~x|fW+f7OF`m#@Blo0_n1gP38m5#8hmpS63}Ko<7`ph@53Rd#)*-+@oaK0<#;e&4(~*0)k+eDGN}Y+4iR^;Y$0|6R6!cdd2*dgnT8d9BV$`;>9t4R@rjzq#FNx97h5!Z%J_H@fnr>8bY9#*n@E@sI3y^j{u2^q*cm@M|yKasS-T$v+ee|JxrPfAIL!SB{xKx2N-e-%zU9l>@)_+27bn|Kpz*f3RcM&%WHzPc4*!|9o5hnVdcQ{D0h=9<vXhc<EO^JoX)W&5gsqe)F;1hj-uf5nFrn{`{Gn-}~UMz4z_7DRup=4}S2$1N%pwK5^p3U3cWC$@tUP4Lx!8YePFuJow}@caDAkm-g;GTN}OOcM18KKY9A!xc7YJ=$=2mdCzCBOC7j>_Tg)c$(=*#FAqPyW7p4p<+|4%-#zxkAKf_p_2F{|#?Zh2$rGRb)eo=TH2makXZPLmk(>7IxpiMP*!3G<|IPzLx9l3bZ^r{We)g7I9=zp%Hge+0r@!#RO}jozZu>X+Up)W4|LG$?wfnxOu76MQz%Tve7mgkq#e(@WfAPwsaSs_8yY+$V{@*>rAN1VYe<^*>AO6nBmx_=7)OG*vGovFz*A<`q{hLR24<CK_&%g3}#@K=I#I^rC{L@>8e}A{R@4!7n!PuE`TkHJ6CvKh{djF~M$9A0A@iTw+zWd+zq3Xzq&wPzP{{Z;u6Zu=+bHDbH`=p;a@Ui!Np?*~QKlT?-v&Zj&LVD}L(dYK04>aAv$H4#GYhQZs2lrk3o1Yoghm6dVzkgHK+;QyoFaPOBt{wZJ`<KSP4?q9MZ0Opf1pL<~ZvM|{s=en|Zn|~oeY+mIZ^w7QfB(7nH=83*{@BMkKeOv4vh$hGJ@CZYum7{Z+I`^3XWln-U^drnrQ?dYIDGORVvOJP!O@e~Wh)<b3m-J@`NQ{)eEH$pU;V`GPwu9V?;Z;N=-}wrcN{Bx@lRjBW9)-Z{7HJ>$NAqLzh~Dlx&MLTbNA*y0&nx4&;8ds;P~GN=YROG-@Ik`7I$K#ktsjF|8ZyvQeQv$K)L;ie|F#Q1BVX%Kcx?SFg-hIo=_FTE^@~`WN7T>GrK=~Lw=v_-u}V8_k8lbBY%Ep?Y^J5{fQ1av-{Pj|MvfQ?GwXCcYX2YbJo~_@?v`5)AqH$e-Bh72ksg9@V)SQLVxmsYq9+8x$l#A4FC1P2U8E8+rRTzYT||cLs%7$l3R)QiH|&p7x^x^rj3%(d|YeZ3EzLu7ixPxr;Y6+vk&hhL!bOC86%H>^2_5yd*kulWM+h<Kk?wXU0<9bH;&y;4yN~qKX>gX9+&>E!v5~#*w&@4hwJZa#(j5P|NXz7JWJ0$)MTmDWcJ=4jDY`><QGZ%nUB0r`S?gBeui8>MeZ<ftahHMI{ToqNB<EH"
    "{`<PmLss>;Nv3_mo+;SqPn@>N!7O?DmYbeH|L8qq$sE^B)m*Rs8`}8e$iOp3`zq!;hp{3~D&$K(_C51wH#Z&tzt(t_^qRAQN3Y+2*4%9xD0uAb`^49$H&z;6R>qHG^<zK6S{G+yJ^v4){x9FWSUU9AKmOgEUe)WT%+sa)AG)Xd>7#4QE6a=Df6sevyzjcVra$!kL$q30*nj)a{)ffV`l(w!ao{%&bpGs+v;KpBYp;Cq(D^&^hxeD>_Y0>=g~Qi==C{w(R{#I*&NsG+^N!<>&ySPyB_+>YE+w!iIX^kWU0N-qqg|M+?9SXZX9JDTn2Jf2pea?;z1TvFDzbrUI~RI!6JncGqAQCWH_(t5>)J7Cst{#u3bd<K&{}Egx`F}|X+?z-qJe4Y_FVo@+A^(F)3ohg*>C*O_qqFhpYQLv=X|G|uX$kA2NQwMuY7uGa^H^Rs_BMu$qtsjp6;pAVN)q*>8ApZ3@tf3WVh4Fl+am<QPBQV<fQPBs%nY;p8m3>46?Xo^*R!*9MubdukBIjJKvJ>DONPY;Vt#cNFbxeq|~4b0$&e)NHh|@bv>xpIF^K_mhiyaALfFnFU53N$C71Bak*^d;mVEu&*-&b4}ZVr5=XL2AVs&+Fh$~E_p-blK@mYwRU^@_dl-fR7Kfu!PSbM0J5#5h+9^vZ!bjV}4JoPJ`7asj#U{7C6#|zFtK00PPX&3?ICd49FyZ&i=!+F(B^jwNo@BghKK4iQkPjInbtB<YxVAtAg`|AmqMv_<@E<=<h4S{vIeui0Ulw=x&AD+Mfg;cD$mn;>@+-t}gCzy={0()!7lN&X@27VW{zSw+mV)Mv#KRt5=Q>f}&lt&e_~8bJzxYjK#LM5^XGIk%=qnG2Ruh)&#{`-#F~znt+H|D#NwqVv!S7+p3Y}JEdlV^_MtTLFRWf?REZ-$M`jdD*^k6Rpy{>!I<+MfkLDLv}ddAd>y2D?Du9Qtn>D`|*bV~M{9OS)3|86E~DTI$HgEzc_WcQM4FE^K;aK>MC#(zVVXPOa^#jd_zQX%0#%b(Kr=--{?H#vM{`4%=56d~}scvZCRmUYhfj}iTA6K^<t3iYILM>?4#d}+Tq4f%B&6~@DuPytXB@A^!%%dSYa-9XH3{T5@MuQ_~*L4>dNNvj?HCzYAzUpo4iw_L4TKF(IM(+m0m8ULcgZ`&)Z0(sm)_?w<c5dGQ&g{-TUFCLlW=Y1Tk+_geuJnZgq!Vg>?@}9MAETvP<Z>@W~!-%BG_5Y)L6aL%!-Ak9ET}^7A7K9?fAQmKanb?Lv&u*nd)ck)L+2C0S>>mChadTP#Jsbep6qzFu{(c0gAhM`x0US&Ip*kgPb}xlO$qL2UUILXb>i;;}`Wn%%(2b=2bG7Py!E65VqHEfFru$5yPiviV_=P$!q|3QkzGM8G7x)G6$!B117u_NXujW9P!~e8E_$!MA;0~ZGRM}AwNNz0<K2>)4XbI_j$Yeo%J*x}xo9tAXZ3f^CuKC4IjvJq}zp!GVd!W9x5q@>4_WJZzQhu{m;LA_iqlGT0<Ucuu{F5*LQ^%!uzw@_>iezo=_Tr@z&+CwH9T=$Fd5!0FzHMdu58H%7+mgv}<Hf+#h4H~?SUbD%Ez)+3tr~fJ#`gUcZtocCx;%hQIhQM5tli10PX^jvJ^aW!q2rnAsVaKJ5(?8ewV&QnJ*Y0$CTcocYl_FEpZ>bDaQvyEz?E~6ta8S6BCWGnOF(HjRC14Dq%)e26SWal^plhj53v#@%VI`elzk>F;Sjkn8pia!6aqofwnChjXL&|$$|Yn<<<*clX<;j57^c_DmXD<bJBy<)?i&&FFClmUrpFPdyW-`&^thc75`1J(br*yKIx7%9J#5bL6(5I3^GWOn6@l*4uQY}a%E6R0p6w^TZ_Ezc)S+oo-_W)`#w?HcFxzxEAq}aqwouT3c#CP+te4(@;W<X=EykiAX|x(Ya@5N~w)IZdNLD17D<d{5Bw?hT=zm={hLm9O+{NLoo(&Nxw<+M`f}<+LQk)f&1}m>|^h;v4pZLBppYk~5ItMe<eVmUM=&;-{Qj~GmU??QET7kuHhP<a4s5d;v3RWT(t@zy&D{%%8ev|UD?~O#fyi#6{(BbLtpWO3qbqSQ)GQ!;WdtxWr(pl(ZgQLR`3!oxD)5d-jmgT_I<oMKW8FogSw;iG%!-y5C^<7T$n%<C4G}fuS844&C-ZJp>Nz+T~@^f{9Jr%>A@~Rki5kAc*dAw|N^NM=;oTHzQq@CYuv@`V%|KK{pHxN1hZ15mU`$$=dl!D|n<iqS6Rf+G;>DOFD|HMkdPpW{;E1+Q{P6Kr?1VD#{p$cd-MEG&ieY#=-VEk)|U!pvE`XdheNRXzcdE=CG{x1>RgDcRc+U?ieCtlEJ23ze4c872#!LoJ3!tAY1qCe;GXDw)+-wZx2P`-1*b|ZNWRA2>&hd(3y^#dgGTP?87N&E#}iVH^yz<v!d%UT@%`6J}|_Z@dOV^E8q8fuB3i`>Nfu6w8;d_DQk^XIlPDhuzi`&Xf#WHtPaH>zD<e7XJ}xf_zdd*he7l$viA`iTJkztjI#rc?C;i(0y7B6&aVdVcvI)1CXimmhxOeDj5g*d5{ErH$|XeP?X_Z&%G^N(bw^jq^jzQ(^8GQr8EMPnu=Fu`gY$DZY0$Q$5ju54G3U*u%HTuR>3YAr>222>Y?u7eVQGUd#Eyqx<F3=$f#IL!^uKaCf<oi_U7ADP&bv#aT&>a<s|B9!U2JshDPZIegclb{5;&Tjbx4{wztkyrPAwf;`Jc-21wZ%)D}t@TH098cm$@yVAQ?AwY9R<AXj{1--t?pQzEt81n})Bi>t+irFj)*e@T7vMn39Tjsw%Dho%N9X{=20nBPSZR{n7&zU``>N!3IyvUvA4DmtCVNy_g9_@<mdD{%fjLzNE)tG&n1iZ10S(MvQe#_(ken+D)0=0XqbcgSbZrit-@Ly=2oY-n*s^|Q!6cGJ3Ym1SI+Ep%NeEp;913xY|!|QFjw<hzKNt5so7}IRcE%OJ{V_OUsTeE!C3jhb>%Gg1t_}yRl9R)(jZJ)9<Lqx762A~cqh+<3w+(z4RTY+W>r4G0l7Hptzk-zQ3v3h$E-oAPlZQIufzs4P3J+^<reCGYm6~DUxpUQMwYa363X$erj+JPwVea&Pd7y!LT-I?Yysl2P~Lx5L&n<89Dm@d~>mp^XsJGT;d-E1M`-*8-C!tVYW{|3KvE%+P_{(p{t05$eeT>"
)
ATLAS_META_B85 = (
    "c-oa+2iIQ3js7be2sN+q^kN_ois{8PHymP&O$^u&n;0Bp|MtClBu%+<_w4S0^Ks5-ibkXIj7In6(Np(t-n)G(rl-z5dg{(o=dMO`vi{oXsqd-bzqST*;(u(Q|7?^$Nn<_va<cUldBE3CZS594>(+Ae_LP|N^hWSRaOvdp$!(*U@Ml^t6Cs>JB7!^Bt^Jv;y|}GC<dfePNHmk%2+z_Im?~JJ5S=N{ZIqO^ZpNN6EpO8)@G8&KpaRC?DOzIBovhs`FA$|B-rPiaaichEi8Xg}mRR#V+h2&{1Mh}5<cLx>%84k6#%u#^raA4#=SDe0l<b8AUdD%w@DdS9B?8HF8{tlYwsRID1J8*zYQZE?3{k8IZKFVFpje^=65GZw%ULAgh?0VgDZ>~~6fm%#Eo_uv!@;RVq6E8}jVOsIDILs~iBfe;9^_d_2kg<9N|d(FNI6Fotb<nQprgrNhC(Gi0uM=hro2LwQsmgG99!Nfuaf3$=K{+1Ur-#K&R>bb0^N;yjVP(IdN6CEhp!W*LU%U>+!%98`5O*lo7zMgvI#C25-HK%Ace16$LNXeO+eefBJMXyN1S1rht?aN^DPo99RbaWW8yh!+}lLUwv8L-JWtZ7GAES92c^A3w9e+XT+rp--AI*5n^<VIHtIdvcjO(|f+KdS7VpDq6UOaT<^ynoVZqN+en=ZI!bzAn@DT}9HW0A^T9;`b!>9s}E3;5OAyzgURob|_PeBVT6gLay0(>4Q+qsot)Mq4<AUiPgYM;}wdLHLs$0TeX_XW{5=XZ4EU&5I=U9YJM(Y~Vfa)6`T(=NiwSREn+y}3@IT_UN((B>TZyiBys+Z;*k3J%YWs*=@quWqzVE{zV8obhIFfgR}AUlYy20QN5I8j&{h7>9}9{X3D8A(D%bnO7(F4Uq~)!Lx0D&e(068|fb;%f?3;=DQA0!MmmjMfKnkzJ(v-ojHhc+n?oeHxL>4bQ~6>(LC-u?Ap%bWWAd(y2z@&8+Qvj%N7D7w(R&h*j}xo&f9=sg-xRUQw|POR#75h^EQG}1<eMLve14Yn)s9!_zcs2Bn5MFsAit?C*p-na#OJVoOf_?%xBox$#i<My}JMpk@rxEhB-m|S<Vi$FdxG&@HbJ#sl0&pFF*>v7qufTx(9#Sk0=kKzE68_P1dxSQ`)ak7TY`(dRPwO|Av{1q}vWi#U3CaSLMVZgc+v&Ml{!4ri1wi?RTOPPLgqH826BNF0PgqD+BF6jG0uA5^YXcc?3acKA?gVaH@ZQ5X~_RVo2lEA|FG}_Hft}aAH6svEeU;J+kC~8}n^O_~Z_ikP1R>2H6=KG@fkaNWg3RbA}?YcJK(L%=2Kqy#v93RM@R;JX`f8PCHZtR@t>Z=s+f$4ePC=I6XvVbb#H`agQBb?{FP6L}4;XT({a`lY)U73zHc$xW0rj-;tP#ak_*<Aldp??yxlj+4A`~#BAmvFb^4mQp6n;aT9kgAz<*_oAU%Lj*J#*?VFgoR-JlNL7v)5hZ`A25jk>fVbe4q@%ZtHuK_OWHDK$Pj&1>YxCF$)fi#jnk;~0`4TvR!Qcn!2KzSNUlGRylV*oF+Tm+JJOd|Vc@EqkXkeql_XfBxwMm;M^g;5nGCtN&-y^<}_>giOZ{dq)IW*ZKJOh3t0AmzFeUW8(1Wz8C9Ez4CPOW33v2l-Rd7bBN}Y}sqm@&N357s#%0fOUW=Uy^{y5)E{V;Spz{w=97|yM*avxeMeF8gHfZW<{4lGD2b*IK<d;G|EH4?GcGgJlD`RJDgsG)*ns?rFDlB!dARYXeSQI8I+KYMpalrJtEPqpk${i>7kOa&6hzbau}Q0RyAw77L*d(uKaL>uZlqltq94<&7fL;IP5j3-l61Q2YzNg*ge3jXSp5Z?dIaLRb4hB-Z$X59g{L9EJAt{Fl8jsMFFI@5at4t%0zk_SIBZS;d$H#4U=Hk2>w~_1<9F_Lo1|rVTeo;8?`dwd$>kgkg$$bF5br-N_d}7k}d_7#JkS-A=EG(@%|BR*}N?W|Kg&MK86YHq|0l40>h6-+u{pBJQBtQD6bCU905~41L8DCOMMP_UYW!uq{sgSZoz&yt+p+?3<Q<?e2{b(Nd8D?F2aKN^j#6J$s}9^tT`HW88J2<Ern}9lu<!>1nDX+p&q_Aky4Z0CA|ZLz+QOvT-QLU;}~|gbO8ukWFvxglE`7}`3Bhq9s`rw{+zLlLg)q%=+1}vLYwY7Kw@el_pD?v;%@=5eA^O%yG;;D;eTPRC52_@&cnXLcI!NhSGx(V@Q1^036v!o@Kcqwz87dEcHktySjGMb7VBEKHNa%#*(wPb1mJ$p^GPJ*g?_~SBOOil6O?wH>kdvMG(!Z^mJQtnvhCCP!9V_tYfx&oJ&K+1zK?b<cF=(LecZDM408|ZwR|Yt`+{FZxSqWXNWVfes*)1KQ3dPA>Sz9ij|Y%p8EHXjzag@AU*g$*K>HoY$<OL0w1)^nomK}Lq5WiJJu7<?+9Oq}Ku1Zy)ynDo0V8J$?#oFG@3F?uWylkR&!jdKg@-WW`~v^UAfyi9lwp3!nHR*xFOvo0>eOI<MV4nW(cYmTII5ivs8Jz)^}6_ucmu?&j$w!v4cymg{s%IkeNA2&8_`Qc_LX7>JXK+V<q_7`B5U&rk;JVTVSTOQntV(CmLpV;P&T1@37nMaV5!;>)4MRM3?F1e^uEP$>d5Z8;d$HA`WwUH2+xm6{ZiPvpf6;1LGgU4Y_F;kLEwC;StC3BF(CXIN|3|>F>*S2f$~)$iGvuEO!lmTCNTisFG$GjlP{*Vw)KOwKaa#4<A)&148jW_<dMLPy$Bs~;^q?g3WDP)<G~E)7CcT+8kI>rHFG@!ZLun>Q}a<Tfx!NYZidb2omKr}p6JgRUL2YyP$IDynP4R+v=AH!c_ny+7!y`X0HwpQepr$9Z<}r!Kx&!MoX6(OnzXbR_{(*gDp`!)pI1F6id*R_S5At8UIx^W=FNp``zwh2G7ZuXxEj8S2Lfs4m|rw)@0Q-L;kLH&_&Sg`+9gh@A`vFHTNLx6td_lU5KK<@_fD}wc@w^u_f};LPxltUdO4czZFP%nkWP1Ab#tSzTQWj<habtN*?1wO=>t>Tw9b2~hAM<41f=Lq#+d13Kah+D#4}I!AwUxEXJ+~%cmS5Qjp8qv^f5HZ9WjU8ycMCEX-A(T2HHVBDuoNUv9d}Is2~Uu4~JqPAfEbOs|+9zZo{~~Zs<!GsjM;|-B(Z_e?+<nq%8*?#osaM65?<<8bu)7x<jqIf+P3co)D&jU~pepfq++<`~F&9_=GZeo@>B^(->an?;uoJrZo8gfSatk$Y|ash2J)b<+`@|b!e|`GwGG#TSS7?H&SKk8?YWL3R;i^$pX6J^ZEc@;ilYX_%Qo`TY69221Jf$Mk64-IeP{P?2@uTZA(v3N>G+=1C#P8iU67L1JICB`Sm#SBjU#30(7dMH1pEWf(dunb4N9^LdU^;-39ImBJ_f}vOw(3rI#iumF+LEem~1L3%D+$_trRfPhKCp(0Kr%YR{sgX1)9VijYCAk)5=GfBiS^^CG{_=L1M7HvU!KzscoVtgWz?X93Zrgk{7-d3j%s?ms}}jZbC&5#m5m74Xg3{ef#UF93Y6km4~2X&k|XC-M@^EP1S4M$DW<$^D5<uZ)m6MLAf!qaZUb"
    "Sy|1DXSXvdyU&aB<gwdz%ZZnAOuQj4(R`}0dGrRClbHCP$a!#+dd$(V-IL&=MzmyVLj@`0!YafL;RPjU*NoVVtIil1x-em6BtR>0wHHB7neQCU3QHPD&aqiz&;S9DeEshIZ@p<r?*e8QkX#0k?8HZKHrk9?Zx^bnbM8sMr*Us(gCUp4d8?N8b~!gvWKt5W>?DX2Fd*nAqn<_jj+b({PvBCnY42?5;o2gDoQJfx4^cw3lPsL(y?u;gR7^1~@l8b|yZEVzZ?Aku&5iZMx36B@Wku#4&sJwZD6&$JD|!*s90YujF}5LR5muZs$99(lGzY43VFpH-TBK)$w;-gR_zsFa=20F9vmB9vq?SBCOEIY@zN0yuFd?CLI3eEB#E<PrMe-O2q$)Kp2PBlk2owx3j#eP@vOLBxi8a>u)OV~-m5=@{W9mDZ+GtK_uEFbcI1Y6&Vjx!EYi!GXrzlz*rJ}~Q+;^gLk!<Rq&~HF#ER%|mT+4l<EX3}u;4N{B(|oR_zNyB;%axhOw$wM}%{*s&CGXr)-$A&LwfvC!j@BJ9_#O<ONszrx_rAQudd@D5NBIE&6C3c3^$#Ub9Psy%LPk#0Im=Jsn)yy-TPuH`;QBO;@<Zm^90}=yyde^Q?33CUz-?h-$NJ}RGJa&j42f@_NBK>OZ%X(bu#O^_?V<}dj7-=w-`R;?RH@zTnQwA+D;JkxT;+&#1<2F$iKI!TuR@uaq`q^=d|TQUle*`+CYj}NjA@x~yWRI?A$cHZnQv!AD}Y&$ck@=Dx04gejL3TG+gTAh+i4zC-!_z{OOAD^r@oakjrtBDGR>oU<~y6?VYeh7Lmc9*q_OxtZfMJd81+wePhunki?`LOv0))LwA6RzqsPN~88Y8)UMI_tpX8B`BjzyI9i%RJeaGQB>wDr|$f)tgF3|PVw|8+Adl^&TR8_PSdrN)SEN8rv#XY?lOX?dQ+4a<Su;x(mze+`@jB|#yO)FhOI^F^xyH)e&8HeO|Qcr``oF9|lB*_Ct9s+{}6$&4~koyi<gu>Xay(0j^TRt7jFIi5`ltH}JgRAY}6vR(sdiFb!+Ovr%Y>5++Pf_L!Y|l1LSU$6bQlL1Y5_!&kXJhpUy$E1RerM-o`r6__!}0`<4~anJ-szqy=bxwKH`M_glclaDjV>(jli!rW03CJ6ZlC?8suy)kBDT4vMYo-xWqF_cF1D!mVn6O1dtBHe2S$b9EL#_*!j{zM7rDj};M42A27|0fpdox>LDJyv<o~xcc+L{(Nf>lBbPDjZIG1qZtDzHkpEIj{X6SD~_%p<omEb_I0_}6{)-2Z@t#2=e&8x^+oV2_>Y}y_S`A(0lvlC!nEH8rhCgt}9DZCg6yu^zj@ahr&aQj~*#m3Gvw>#7c?L{QQcV%F`Gm@$iFN_5g%@>6gXqN$JL8vmon#PhrGAsy7e0w@+MSDp`cp3-}guDvfOSWMl;OVOPl@R55V_5@gS<5;i%lpQ{E*`f83r-`dR3j~fb0Da2kraYnzbr3d++JJzE0PS_AJVG`vAT)S-fvN-B5{7~j~W$$LP>ApTE1R2EVQ@Vlh&_O{TZp?q?>O@Q794eNO)6f#Fi1LO-Xef@iu&SSqbN*;Jy)*;dfwVzOMmrp~dRCx^=GiB&9-x$;RJ@_3=iggGG^g@aslC6xXz{^%3GE6RKvDLHSsoa~HNg5!+vP@~K??mgO(tB4L!^`;gBh;4Z6tF7S9Ed?6ub*~*tv0Jn_z3bm#O$9qwVs^F}gI5;L<l0wmC%w<VVE~{JtXy=okR2AquvmhteC*Yeoo*d0J!EM73CIEYvB#WfB#y0?L?XXV#-0c;18!J=sOj>ZBl5Q}=(xV{mBo2Jq#tr17qbMB`SQzk~)Z#1yZptG(^VA32f-+RyTvzMwk#%<SOi>^<6{9Xo+?IES#X^3-@l_>snWLawn3}xkPm%{&ra~#XVXnBp6SnRGr72svv5O*d>zDRl<kOR7fB%B&9Blj^U}X{o!L14H_u<LPau&bBXpD%K-LV%Col{*ndVou}YwbGEZxS;5o{dm`mxRlH#6t-}lU$?bymJ>)lJ-Y<?ooA;M;#}4nKCJiAcmuRED5`1#1nZ2;w4;rU}#V|h_})xKb3<A*^TAza$3S%aB^^?RSm=<)nq(z=vJ*DIrwx;ydi~IyphllT7$?T#6uzga)^T)*ZADvafoVITxT#<e1|kEWf+lh$m$F#ru8E%4!Iuq`-X}`;gh%aB!O5<P8bzO(>$qd@UmgzXljoP>`pr(wha-RV?^u+L`)?;tT$x_#MR{H0pkFOt5r`|@am#?xZ1L`KO-q64waG+Q7~M6ls)imzF}dq2^7Q3Sh$Mcm>l2>QX4c7Iu@=HB?JEHSh%*B6Tzx)1tCdfftLs<?iqRTlYoPHQY#1X(%-fIXQfPp87h#q0^yqLA|jN6NO+3!66abah+F!5DM#A3a~X(93nB7jqF)GHo<x!!TX7>?S_?m)@0%;~P)qYUesAGJOzjEoWv&?E=F*y9K~_a3iR~rtRsN)koB4q+3hX6C*!6ymzibS6sx2)<z0RK?Qu7SefOreDJ}TfFa^=%4l>zS}#_#&SC6!Y9{y@7WEexGUpmR$*Dn2Z)o8^gBk#2Fh^)Ca^&G?**h3Q9}>$@QINcdaKxbO*-Te}+M5#(mm_FG4Yo5I2m5Uw0o8TkJc;W#hzU(ovl`U4Z1j&7@47zMaZz6nU(_!n}k-?x7$IhQ@7K(^U6Mz#M%b!|2XoKRnNNh;v?D_oXppndxljrY6utMX<L_?^?tpw^`%l<qUG;SJG@BRZyaIZRfdnAR0FNU}YBa0aF=MW*sCDRLc9P4yx*d-_(snc1HkUY=c8`s)W+y}xOQma_T1KO6lmy)0OM71W&p(AGN56BN(Jve?aSDSF-8!4HxS3|y*enoNI$0hYmM4PZ8#Wg`77l3hsRNFEf*R<+~=j)FqjsOpm14gh6qnIswn$pTRBc6?6~mMo#}Meob^mb$J=^jCQc=l&TIRUnJI=Z?<@QrfUT$={^(MGPUe3K!tmSe5|~5#-$z1@tq=V%^gJ5iplBI%xGDinpXlzMa8i5aK%GiGnaJ;aZUBFg9nI&b35Khq0pHmcNgcz}{hO9Svz97KLa0D-ey%24kZf=R(AVP^=*w!PqE%BOJllXv5;y8;Xrijj3OK8;Xrig~v4=enhd+uPC6Q*yz{T)-Y@gLF|HS2wL3?BiN{B4>i)F4@IzPaQ+-k6~S890IdB#09YrdNIzOK0ayvw{?so-Pb=<(an>oJONCY3J|OOAq{>b7q_Ung2rJrJfNn<!yKUV;(kC}USn=7O3&aKpo13fZ1VC8v=J6D!bS{;wb9;nEHwat(1fE+uw@UCwfs9<}fMFZjwtc`^29p|j>V#rZhP)S`Wt6Gzuukb*)UxdfToXi68e8!WgVu5ODDZRFIU!NAG-rg<rMU>s+%;FOSKc?D;|fzgMbs=e3>%U(*Vc?GW}PH9A1hVN+#K2kA7vJ1>CL}9g61@Ef+A+mOZL*)24a(I;+jCLERgu()j_QDt^bs>B~Q6)e_KJ|ZXRT8>&odnnq=M0^R9eEx^I6^KI<N(*+8uACpdxFQWt(c)R48~2Ou_fb!xZpkL44(JwrgT&MobXVpl-`#Wul7*=0kqd0hY~mQoeFiGX6GTNM9G"
    "`8|sLJV3FjE+>CcUOXVt$z5I23yjFLjLBJVmi8+OOLiPxmAW=+hqv+*iY+|T=rgX#Z?+601{7OzGmi<yR#nq|X4V@kQ_1_2W@ejW<YrMov1xT2H}qD5_S`TO|NKW?`rp*7xAe~=ik0?p%RsSZ_B9Q~9ypuZ@=Urn1fW=-SJ45*8b4UbfMQc#Cc2~7MJM(#q1c?4o&79znfrF2*y5L+As<`Q(tc0szgR+fMzO*u=QvGAvB549MLM>Wg`Wp{Icq05pjcVALV*Vm8`9DrAa)XH2eG+^r9XpM?%&G28;FfXPQbbyh&AhoCyH*dggcE7-~wW;PIr)t)zH8nOt!aw1+gU!b~F%?i>;}_lm)~h4R=Jmq3{<Q8PR3~vGI^7Al58CrGr>o<mCODijB@qA#(<?t}O0<0I_lLpaY0y0dhso@adnTSSJ%phJMb&M)kq`q0ES4&HpbATPLj1es!-}H3rwNbex8blkw<p?p5cSAm%h|os7Y^EUfMzw;c9!Qtn3?cYf&S_UGmIu-F~d#^?+3@m+7{{x8Z?G%G`B`~$!?Q|MO`&cQ|z1e;E6IoK?6U@zG4>tGz(|E%U_#px(NM(VKka^oCq5Povw2RT>?D`Pw7U}vY`dk)qt3vdqB%mGJ#RgaUiJ3?l{x^`jMOs6)q;?{}Qk)LyXh2mq3{5hjwSXvUzsWrbMpOX5z<Y7st&^+g1Nu_qZUqfa2zzOsBI)D8~%|%{B(Ec}lzw~v|z&8+<LYqhJ{Y|NB-S>Y>pUl8c@Bg+`8t&WAD*)K>`Hs{&YJdH_^<DWeV$Toi4O|vkcGG=dzLn5(io)jy@{5T3dGOO0*)05g1b|uEewCk(^)+)h&nH+niJ&uZq1Q44zw!?NYrOQYt^a2T^K1Xl^$C2}{sr3mxu^!Bz(CYw?Ee)4OkB<p6~2|{A3fD2%_r>UxvVf{*M3Dqf}ErB1N18L89f+-S7CH?833=|4+FRz*tIEoXa@}J8dTwy3~Z>PDjhdp*Sp1FNm^A9%W6tD<fk)PwPJhVMp1!Zoxn}4qS?)VORC%VJN_P*J3Gyz6$Lr?#r51)#3m--r2Pl^u@se@29Y225-RIP>HiZ{!Y}jO0b;YFDzQDp-_?2rkwY3v2~w!bet}#~nB>_i3B<vT`@N^d8{oft&-*Y9GsxexLIPYiv9APq2K{!f=7rA(kdK#j`#isCd5`Q@t4w~^E8njFL%nnh|Jwc^EyCFKe<UA`GM`<e|Ik_i$iJHg*AT>|e=8w?oR4y^CQZto<`M!nPX1EJEU?wq!G!j(RScV<i2}h^LST-GTtcAw?%F<j34u?CL@pr+W^pFHf*@p36W{7bdIdpLUGeSgdj&y^2h(Z=L2^qV>h%Mn3jBReui0hP8nXJnIaLhM8j3nzEn85`S{1TZy~fUn)s4R>(T+E_94G&vgdDBPQS+|F&dR8WmFkDNy`tT=Ux^M=9BW0i-cK^qq^lz(4IQzz8d`D3ZnzJlgf_&<t+xtViL3jnffD_~|4DwbY}7cd8bI-&uMM$k)j&zH*@YXb2B_#&ouV7dXS1D*yH(HTJm8C=c(%BuKWb-7S=v!LTf@>G<tzVvdy@LteS4Pj*nNA^!jN5il^;dex1(sbS#UhLA?;elc<}+qkawk`+5Ne2(X8^{KY#zL){*S`zos{s9Y3g<jf%heGx*=+(<{=qQ4jHZZnUq^gN$Zg;SWQ{N1A!1k0AOyJ@ZO!`+3gmgV(MdKkOV+n<o$D0|+v^{`l!OdRhpx0l%+7Ce-$bsF_##Ds(>&K3ub*^^Zg5m43Wh`<Ef{8tW<_e6N;6lTRMX2fWzz*#Cljz{>r5CIP?D=F`&ubATPYoYxncbO=58Yu+`KRc>G5Yq#~>F9LiywAaC3U6Nl~-_L(pKI`1ie+9w0Ec2rvR`_QyHP*w*0;A(VIjn3<(O0X6byoWK{0ypLoeG*v?~J?!{R6i}+gz(3a;_oi)?za;{^{jaB@ji8mG;<vAK^Rs5wG6AR}RqUNc;J3$ybHi-wip}7~C{ZXdj!ICZRawT%(A3G=U%FH~F}|OYTSc-Lq~QJ>^PYS?}k$qwj#BPM_i5)vynK`iK2L<0@vC{r;jQii12g<LX64$Nk=e=|wsD*q*5F>r=1HABK!;6j$cqT6^6<40+-60p#P_zQT}kO~$nLG-O<ZtIN6%<#!iU)x(f+jd9hJNAka5V19bY{sZlCIIo^>rB6)v{h#0gL*?w6+!}6m;^!2%PBjBAS21$ietfT?R#)m^K)Z?o{4hx9VShrcuGWb-C0o7GU3Wm$P^&lbka+!u{Hpcdt{Q6f;x^pyKHg9({ckALN5p;It9Q0}uDGul@UDl6yic}z@5N`^_M1)(wBqwPj4TZZ_TNGiRm?4~`S|hU{|3vE61V"
)

_bits = zlib.decompress(base64.b85decode(ATLAS_B85))
ATLAS = bytearray(ATLAS_W * ATLAS_H)
for _i in range(ATLAS_W * ATLAS_H):
    ATLAS[_i] = (_bits[_i >> 3] >> (7 - (_i & 7))) & 1
FONTS = json.loads(zlib.decompress(base64.b85decode(ATLAS_META_B85)))

def text_w(key, s):
    g = FONTS[key]["g"]
    return sum(g[ch][4] for ch in s)

def line_h(key):
    m = FONTS[key]["m"]
    return m[0] + m[1]

ISSUES = []

def draw_text(cv, key, x, y, s, col, max_w=None):
    """Draw s with ascender top at y. Returns the end x. Records an
    issue if the text is wider than max_w."""
    w = text_w(key, s)
    if max_w is not None and w > max_w:
        ISSUES.append(f"wide {key} {s[:24]!r} {w}>{max_w}")
    g = FONTS[key]["g"]
    pen = x
    for ch in s:
        gx, gy, gw, gh, adv, dx, dy = g[ch]
        if gw and gh:
            base = gy * ATLAS_W + gx
            for row in range(gh):
                off = base + row * ATLAS_W
                for cxi in range(gw):
                    if ATLAS[off + cxi]:
                        cv.set(pen + dx + cxi, y + dy + row, col)
        pen += adv
    return pen

def draw_right(cv, key, x_right, y, s, col, max_w=None):
    return draw_text(cv, key, x_right - text_w(key, s), y, s, col, max_w)

def draw_center(cv, key, cx, y, s, col, max_w=None):
    return draw_text(cv, key, cx - text_w(key, s) // 2, y, s, col, max_w)

def wrap(key, s, max_w):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        t = wd if not cur else cur + " " + wd
        if text_w(key, t) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

# ---------------------------------------------------------------- palette
NAVY = (14, 42, 71)
INK = (26, 26, 26)
CREAM = (247, 242, 231)
WHITE = (255, 255, 255)
RED = (179, 35, 27)
GREY = (88, 88, 88)
LGREY = (140, 140, 140)
BORD = (198, 190, 172)
GOLD = (238, 176, 44)
CHIPCOL = {"CONFIRMED": (30, 125, 50), "OFFICIAL": (21, 101, 192),
           "REPORTED": (178, 106, 0), "CLAIM": (106, 27, 154),
           "TODAY": (84, 110, 122)}

def pin(cv, cx, cy, n, r=10):
    cv.circle(cx, cy, r + 1, WHITE)
    cv.circle(cx, cy, r, RED)
    s = str(n)
    draw_text(cv, "sansb11", cx - text_w("sansb11", s) // 2, cy - 6,
              s, WHITE)

def tag(cv, x, y, w, h, s):
    tw = text_w("sansb11", s) + 12
    cv.rect(x + w - tw, y + h - 18, tw, 18, RED)
    draw_text(cv, "sansb11", x + w - tw + 6, y + h - 15, s, WHITE)

def scene_kyiv(cv, x, y, w, h):
    cv.grad(x, y, w, h, (38, 52, 74), (96, 108, 128))
    cv.circle(x + int(w * 0.80), y + int(h * 0.20), max(6, h // 9),
              (214, 220, 228))
    # apartment block, centre
    bx, by = x + int(w * 0.34), y + int(h * 0.30)
    bw, bh = int(w * 0.34), int(h * 0.70)
    cv.rect(bx, by, bw, bh, (196, 200, 206))
    cv.rect(bx - 4, by - 5, bw + 8, 6, (120, 126, 134))
    for r in range(4):
        for c in range(4):
            lit = (r * 4 + c) % 3 == 0
            cv.rect(bx + 8 + c * (bw // 4), by + 10 + r * (bh // 4),
                    bw // 6, bh // 6, GOLD if lit else (70, 80, 96))
    # explosion at roof right + smoke
    ex, ey = bx + bw - 6, by - 2
    for dx, dy, rr, col in ((0, 0, 13, (255, 122, 26)),
                            (-8, 4, 9, (255, 176, 66)),
                            (7, 5, 8, (255, 90, 20))):
        cv.circle(ex + dx, ey + dy, max(3, rr * h // 140), col)
    for i in range(3):
        cv.circle(ex + 16 + i * 13, ey - 8 - i * 6, 7 + i * 2,
                  (150, 156, 164))
    # quadcopter drone, top-left, with dashed path
    dx0, dy0 = x + int(w * 0.13), y + int(h * 0.16)
    cv.rect(dx0 - 9, dy0 - 3, 18, 6, (16, 18, 22))
    for sx, sy in ((-14, -8), (14, -8), (-14, 8), (14, 8)):
        cv.line(dx0, dy0, dx0 + sx, dy0 + sy, (16, 18, 22), 2)
        cv.circle(dx0 + sx, dy0 + sy, 3, (16, 18, 22), fill=False)
    for i in range(6):
        cv.rect(dx0 + 22 + i * 11, dy0 + 10 + i * 5, 5, 2, (200, 60, 40))
    # flag at half-mast, left
    fx = x + int(w * 0.07)
    cv.rect(fx, y + int(h * 0.18), 2, int(h * 0.82), (30, 30, 30))
    cv.rect(fx + 2, y + int(h * 0.42), 26, 8, (38, 92, 180))
    cv.rect(fx + 2, y + int(h * 0.42) + 8, 26, 8, (246, 205, 40))
    cv.rect(x, y + h - 8, w, 8, (24, 28, 34))
    tag(cv, x, y, w, h, "DAY OF MOURNING")

def scene_hormuz(cv, x, y, w, h):
    cv.grad(x, y, w, int(h * 0.42), (240, 150, 80), (250, 196, 120))
    cv.rect(x, y + int(h * 0.42), w, h - int(h * 0.42), (18, 52, 86))
    for i in range(7):
        wx = x + (i * 53) % w
        cv.line(wx, y + int(h * 0.62) + (i % 3) * 9, wx + 22,
                y + int(h * 0.62) + (i % 3) * 9, (70, 120, 160), 2)
    # tanker: hull, deck, superstructure, containers
    hx, hy = x + int(w * 0.06), y + int(h * 0.52)
    hw = int(w * 0.68)
    cv.poly([(hx, hy), (hx + hw, hy), (hx + hw - 16, hy + 16),
             (hx + 10, hy + 16)], (24, 24, 28))
    cv.rect(hx + 4, hy - 4, hw - 30, 5, (150, 40, 34))
    cols = [(196, 60, 40), (40, 110, 180), (60, 160, 90), (230, 170, 50)]
    for i in range(4):
        cv.rect(hx + 34 + i * 26, hy - 16, 24, 12, cols[i])
    sx = hx + hw - 52
    cv.rect(sx, hy - 30, 30, 27, (235, 235, 230))
    cv.rect(sx + 4, hy - 26, 22, 4, (40, 80, 120))
    cv.rect(sx + 12, hy - 38, 6, 9, (60, 60, 60))
    # blast + fire at the bow waterline
    bx, by = hx + hw + 2, hy + 8
    for dx, dy, rr, col in ((0, 0, 12, (255, 122, 26)),
                            (6, -6, 8, (255, 190, 80)),
                            (-6, -4, 7, (255, 90, 20))):
        cv.circle(bx + dx, by + dy, max(3, rr * h // 140), col)
    # naval mine, right
    mx, my = x + int(w * 0.88), y + int(h * 0.60)
    cv.circle(mx, my, 11, (20, 20, 24))
    for a in range(8):
        import math
        cv.line(mx, my, mx + int(15 * math.cos(a * 0.785)),
                my + int(15 * math.sin(a * 0.785)), (20, 20, 24), 2)
    cv.line(mx, my - 15, mx, y + int(h * 0.30), (90, 90, 90), 1)
    tag(cv, x, y, w, h, "HORMUZ LIVE")

def scene_kim(cv, x, y, w, h):
    cv.grad(x, y, w, int(h * 0.62), (250, 170, 90), (252, 214, 160))
    cv.circle(x + int(w * 0.16), y + int(h * 0.30), max(7, h // 8),
              (255, 226, 150))
    cv.poly([(x, y + int(h * 0.62)), (x + int(w * 0.30), y + int(h * 0.34)),
             (x + int(w * 0.55), y + int(h * 0.62))], (96, 110, 88))
    cv.poly([(x + int(w * 0.45), y + int(h * 0.62)),
             (x + int(w * 0.75), y + int(h * 0.40)),
             (x + w, y + int(h * 0.62))], (80, 96, 76))
    ty = y + int(h * 0.66)
    cv.rect(x, ty + 22, w, h - (ty - y) - 22, (52, 46, 40))
    for i in range(12):
        cv.rect(x + 8 + i * (w // 12), ty + 26, 10, 4, (30, 26, 22))
    cv.line(x, ty + 24, x + w, ty + 24, (150, 150, 150), 2)
    # armoured train: three green cars
    gx = x + int(w * 0.10)
    for i in range(3):
        cx0 = gx + i * int(w * 0.27)
        cv.rect(cx0, ty - 24, int(w * 0.25), 24, (26, 84, 52))
        cv.rect(cx0, ty - 28, int(w * 0.25), 5, (18, 60, 38))
        cv.rect(cx0, ty - 12, int(w * 0.25), 3, GOLD)
        for k in range(4):
            cv.rect(cx0 + 6 + k * 15, ty - 21, 10, 8, (250, 240, 190))
        cv.circle(cx0 + 12, ty + 3, 4, (20, 20, 20))
        cv.circle(cx0 + int(w * 0.25) - 12, ty + 3, 4, (20, 20, 20))
    cv.circle(gx + int(w * 0.27) + int(w * 0.125), ty - 16, 6, RED)
    # station sign: TO PYONGYANG with arrow
    bx, by = x + int(w * 0.585), y + int(h * 0.08)
    cv.rect(bx, by, 104, 17, WHITE)
    draw_text(cv, "sansb11", bx + 5, by + 3, "TO PYONGYANG", INK)
    cv.poly([(bx + 108, by + 5), (bx + 118, by + 8), (bx + 108, by + 12)],
            INK)
    # NK flag on a pole, left
    fx = x + int(w * 0.05)
    cv.rect(fx, y + int(h * 0.10), 2, int(h * 0.44), (40, 40, 40))
    cv.rect(fx + 2, y + int(h * 0.10), 24, 13, WHITE)
    cv.rect(fx + 2, y + int(h * 0.10) + 2, 24, 3, (30, 70, 160))
    cv.rect(fx + 2, y + int(h * 0.10) + 5, 24, 4, (215, 40, 40))
    cv.rect(fx + 2, y + int(h * 0.10) + 10, 24, 3, (30, 70, 160))
    tag(cv, x, y, w, h, "DAWN RETURN")

def scene_bank(cv, x, y, w, h):
    cv.grad(x, y, w, h, (24, 54, 92), (44, 84, 128))
    # bank shifted left so its base bar and right column clear the
    # bottom-right tag (tag left edge is x+128 in scene coordinates)
    cx = x + int(w * 0.36)
    hw = w // 4
    cv.tri((cx - hw, y + int(h * 0.30)), (cx + hw, y + int(h * 0.30)),
           (cx, y + int(h * 0.06)), (232, 230, 220))
    cv.rect(cx - hw, y + int(h * 0.33), 2 * hw, 4, (232, 230, 220))
    for i in range(4):
        px = cx - hw + 6 + i * (2 * hw - 12) // 3
        cv.rect(px, y + int(h * 0.44), 6, int(h * 0.36), (232, 230, 220))
    cv.rect(cx - hw - 4, y + int(h * 0.84), 2 * hw + 8, 4,
            (232, 230, 220))
    tag(cv, x, y, w, h, "13:30 UTC")

def scene_strike(cv, x, y, w, h):
    cv.grad(x, y, w, h, (52, 58, 66), (92, 98, 106))
    cv.rect(x + int(w * 0.06), y + int(h * 0.18), int(w * 0.44),
            int(h * 0.58), (196, 202, 208))
    cv.rect(x + int(w * 0.10), y + int(h * 0.26), int(w * 0.36),
            int(h * 0.20), (40, 70, 100))
    cv.circle(x + int(w * 0.15), y + int(h * 0.62), 4, (250, 220, 120))
    cv.circle(x + int(w * 0.41), y + int(h * 0.62), 4, (250, 220, 120))
    cv.rect(x + int(w * 0.06), y + int(h * 0.80), int(w * 0.44), 3,
            (30, 30, 30))
    bx, by = x + int(w * 0.58), y + int(h * 0.10)
    cv.rect(bx, by, int(w * 0.36), int(h * 0.50), WHITE)
    draw_center(cv, "sansb13", bx + int(w * 0.18), by + int(h * 0.16),
                "STRIKE", RED)
    cv.rect(bx + int(w * 0.17), by + int(h * 0.52), 3, int(h * 0.28),
            (90, 60, 30))
    tag(cv, x, y, w, h, "24-HR STRIKE")

def scene_sale(cv, x, y, w, h):
    cv.grad(x, y, w, h, (240, 234, 214), (228, 218, 192))
    # price tag as a bordered card on the left, sized to hold the
    # three text lines and clear of the bottom-right tag (whose
    # left edge is x+96 in scene coordinates)
    cv.rect(x + 6, y + 2, 86, 42, (252, 248, 232))
    cv.frame(x + 6, y + 2, 86, 42, RED, 2)
    cv.circle(x + 15, y + 11, 4, WHITE)
    cv.circle(x + 15, y + 11, 4, RED, fill=False)
    cv.line(x + 15, y + 11, x + 8, y + 4, (120, 100, 60), 1)
    draw_center(cv, "sansb13", x + 49, y + 5, "SALE", RED)
    draw_center(cv, "sansb11", x + 49, y + 20, "PRICES", INK)
    draw_center(cv, "sansb11", x + 49, y + 32, "DROPPED", INK)
    tag(cv, x, y, w, h, "COURT RULING")

def scene_climate(cv, x, y, w, h):
    cv.grad(x, y, w, h, (16, 36, 64), (30, 62, 100))
    sx, sy = x + int(w * 0.20), y + int(h * 0.36)
    cv.circle(sx, sy, int(h * 0.20), (255, 150, 40))
    import math
    for a in range(8):
        cv.line(sx + int(h * 0.26 * math.cos(a * 0.785)),
                sy + int(h * 0.26 * math.sin(a * 0.785)),
                sx + int(h * 0.36 * math.cos(a * 0.785)),
                sy + int(h * 0.36 * math.sin(a * 0.785)),
                (255, 170, 60), 2)
    bars = [(0.30, (240, 180, 60)), (0.48, (240, 130, 40)),
            (0.66, (235, 90, 30)), (0.86, (220, 50, 30))]
    for i, (f, col) in enumerate(bars):
        bx = x + int(w * 0.44) + i * int(w * 0.13)
        cv.rect(bx, y + int(h * (0.92 - f)), int(w * 0.10),
                int(h * f), col)
    tag(cv, x, y, w, h, "EUR112BN HIT".replace("EUR", "€"))

def scene_flu(cv, x, y, w, h):
    cv.rect(x, y, w, h, (238, 244, 250))
    cx, cy = x + int(w * 0.20), y + int(h * 0.46)
    cv.circle(cx, cy, int(h * 0.30), (30, 110, 190))
    cv.rect(cx - 3, cy - int(h * 0.20), 6, int(h * 0.40), WHITE)
    cv.rect(cx - int(h * 0.20), cy - 3, int(h * 0.40), 6, WHITE)
    pts = [(x + int(w * 0.44), y + int(h * 0.74)),
           (x + int(w * 0.58), y + int(h * 0.62)),
           (x + int(w * 0.68), y + int(h * 0.66)),
           (x + int(w * 0.80), y + int(h * 0.40)),
           (x + int(w * 0.92), y + int(h * 0.22))]
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], RED, 2)
    for px, py in pts:
        cv.circle(px, py, 3, RED)
    tag(cv, x, y, w, h, "3,834 IN BEDS")

def scene_sydney(cv, x, y, w, h):
    cv.grad(x, y, w, int(h * 0.72), (250, 176, 84), (252, 214, 150))
    cv.rect(x, y + int(h * 0.72), w, h - int(h * 0.72), (44, 96, 140))
    sx, sy = x + int(w * 0.82), y + int(h * 0.26)
    cv.circle(sx, sy, int(h * 0.17), (255, 196, 60))
    # harbour bridge arc
    for t in range(41):
        f = t / 40
        bx = x + int(w * 0.08) + int(f * w * 0.62)
        by = y + int(h * 0.72) - int(h * 0.34 * (1 - (2 * f - 1) ** 2))
        cv.rect(bx, by, 3, 3, (50, 56, 62))
    cv.rect(x + int(w * 0.08), y + int(h * 0.40), 4, int(h * 0.32),
            (50, 56, 62))
    cv.rect(x + int(w * 0.66), y + int(h * 0.40), 4, int(h * 0.32),
            (50, 56, 62))
    # thermometer
    tx = x + int(w * 0.90)
    cv.rect(tx - 3, y + int(h * 0.18), 6, int(h * 0.52), WHITE)
    cv.rect(tx - 2, y + int(h * 0.24), 4, int(h * 0.46), RED)
    cv.circle(tx, y + int(h * 0.76), 7, RED)
    tag(cv, x, y, w, h, "40-41C PEAK".replace("41C", "41°C"))

def scene_bolton(cv, x, y, w, h):
    cv.grad(x, y, w, h, (214, 198, 168), (196, 178, 146))
    # folder kept left and inside the scene: right edge x+100
    # clears the bottom-right tag (left edge x+110), and the paper
    # lines stay inside the folder (they previously spilled below)
    fx, fy = x + int(w * 0.16), y + int(h * 0.08)
    fw, fh = int(w * 0.36), int(h * 0.80)
    cv.rect(fx, fy + 6, fw, fh, (196, 156, 92))
    cv.rect(fx, fy, int(fw * 0.42), 10, (176, 138, 76))
    cv.rect(fx + 6, fy + 22, fw - 12, fh - 26, (240, 232, 210))
    for i in range(2):
        cv.rect(fx + 10, fy + 25 + i * 8, fw - 20, 3, (170, 170, 170))
    bx, by = fx + fw // 2, fy + fh // 2 + 2
    tw = text_w("sansb11", "SECRET") + 10
    cv.frame(bx - tw // 2, by - 9, tw, 17, RED, 2)
    draw_text(cv, "sansb11", bx - tw // 2 + 5, by - 6, "SECRET", RED)
    tag(cv, x, y, w, h, "SENTENCING")

def scene_bitcoin(cv, x, y, w, h):
    cv.grad(x, y, w, h, (20, 24, 34), (36, 44, 58))
    cx, cy = x + int(w * 0.22), y + int(h * 0.48)
    cv.circle(cx, cy, int(h * 0.30), (247, 147, 26))
    draw_center(cv, "sansb30", cx, cy - 17, "B", WHITE)
    pts = [(x + int(w * 0.44), y + int(h * 0.20)),
           (x + int(w * 0.55), y + int(h * 0.38)),
           (x + int(w * 0.61), y + int(h * 0.60)),
           (x + int(w * 0.75), y + int(h * 0.42)),
           (x + int(w * 0.90), y + int(h * 0.26))]
    for i in range(len(pts) - 1):
        col = RED if i < 2 else (60, 190, 90)
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], col, 2)
    for px, py in pts:
        cv.circle(px, py, 2, WHITE)
    tag(cv, x, y, w, h, "STEADIES")

def scene_return(cv, x, y, w, h):
    cv.grad(x, y, w, h, (36, 62, 96), (90, 120, 156))
    for i, bw in enumerate((0.16, 0.13, 0.20, 0.11, 0.15)):
        bx = x + int(w * (0.04 + i * 0.17))
        cv.rect(bx, y + int(h * (0.78 - bw * 2.2)), int(w * 0.13),
                int(h * bw * 2.2), (22, 30, 42))
    # plane climbing with trail
    px, py = x + int(w * 0.60), y + int(h * 0.30)
    cv.poly([(px, py), (px + 26, py + 6), (px + 4, py + 10)], WHITE)
    cv.poly([(px + 6, py + 2), (px + 2, py - 6), (px + 12, py + 1)], WHITE)
    for i in range(5):
        cv.rect(px - 8 - i * 9, py + 12 + i * 3, 5, 2, (200, 210, 220))
    # tricolour flag
    fx, fy = x + int(w * 0.80), y + int(h * 0.36)
    cv.rect(fx, fy, 2, int(h * 0.30), (30, 30, 30))
    cv.rect(fx + 2, fy, 20, 4, (252, 209, 22))
    cv.rect(fx + 2, fy + 4, 20, 4, (0, 56, 147))
    cv.rect(fx + 2, fy + 8, 20, 4, (206, 17, 38))
    tag(cv, x, y, w, h, "EXILE ENDS")

def scene_chess(cv, x, y, w, h):
    cv.rect(x, y, w, h, (240, 236, 226))
    sq = int(h * 0.20)
    for r in range(4):
        for c in range(4):
            if (r + c) % 2:
                cv.rect(x + int(w * 0.06) + c * sq, y + int(h * 0.10)
                        + r * sq, sq, sq, (120, 84, 52))
    bx, by = x + int(w * 0.52), y + int(h * 0.82)
    cv.poly([(bx, by), (bx + 8, by - int(h * 0.44)),
             (bx + 16, by - int(h * 0.50)), (bx + 24, by - int(h * 0.44)),
             (bx + 32, by)], (24, 24, 24))
    cv.rect(bx + 13, by - int(h * 0.62), 6, 12, (24, 24, 24))
    cv.rect(bx + 10, by - int(h * 0.56), 12, 5, (24, 24, 24))
    cv.rect(bx - 3, by, 38, 4, (24, 24, 24))
    wx, wy = x + int(w * 0.76), y + int(h * 0.82)
    cv.circle(wx + 10, wy - int(h * 0.30), 8, WHITE)
    cv.circle(wx + 10, wy - int(h * 0.30), 8, (24, 24, 24), fill=False)
    cv.poly([(wx, wy), (wx + 4, wy - int(h * 0.20)),
             (wx + 16, wy - int(h * 0.20)), (wx + 20, wy)], WHITE)
    cv.rect(wx - 3, wy, 26, 4, (24, 24, 24))
    tag(cv, x, y, w, h, "GAME 9 TODAY")

# ---------------------------------------------------------------- map
LAND = (133, 166, 94)
SEA = (223, 232, 221)
CONTINENTS = [
    [(-165, 68), (-140, 70), (-120, 71), (-105, 68), (-92, 66),
     (-82, 66), (-78, 62), (-84, 58), (-92, 58), (-97, 52), (-94, 48),
     (-89, 43), (-87, 41), (-83, 38), (-79, 33), (-81, 30), (-80, 26),
     (-84, 22), (-90, 20), (-94, 18), (-97, 16), (-90, 14), (-86, 12),
     (-83, 9), (-79, 9), (-82, 14), (-87, 16), (-90, 21), (-97, 24),
     (-102, 29), (-108, 31), (-114, 34), (-120, 38), (-124, 46),
     (-130, 54), (-140, 60), (-152, 60), (-162, 62)],
    [(-79, 9), (-75, 11), (-70, 12), (-62, 10), (-55, 6), (-50, 0),
     (-44, -3), (-35, -8), (-39, -14), (-40, -20), (-45, -24),
     (-50, -30), (-54, -34), (-58, -39), (-62, -42), (-65, -46),
     (-67, -50), (-68, -54), (-71, -54), (-73, -50), (-73, -44),
     (-72, -38), (-70, -30), (-70, -22), (-70, -18), (-75, -15),
     (-77, -11), (-80, -6), (-81, -2), (-80, 3), (-78, 6)],
    [(-9, 37), (-9, 44), (-4, 48), (0, 50), (7, 54), (10, 57),
     (18, 56), (21, 55), (24, 59), (29, 60), (31, 65), (40, 66),
     (55, 68), (75, 68), (95, 67), (115, 68), (135, 66), (155, 65),
     (170, 66), (179, 64), (170, 60), (162, 58), (156, 52), (150, 45),
     (142, 42), (138, 36), (129, 33), (126, 38), (122, 37), (120, 32),
     (121, 28), (115, 23), (109, 19), (107, 12), (104, 8), (100, 6),
     (98, 10), (96, 16), (92, 21), (88, 22), (85, 19), (80, 13),
     (77, 8), (75, 13), (72, 20), (66, 25), (61, 25), (56, 27),
     (54, 24), (59, 22), (55, 17), (52, 15), (48, 14), (44, 12),
     (43, 17), (39, 21), (35, 28), (36, 36), (30, 36), (27, 37),
     (23, 36), (19, 40), (15, 38), (12, 44), (8, 44), (3, 42),
     (0, 39)],
    [(-5, 50), (-3, 53), (-5, 56), (-8, 55), (-6, 52)],
    [(130, 31), (133, 34), (137, 35), (140, 37), (141, 40),
     (142, 44), (140, 45), (138, 38), (135, 34)],
    [(-6, 35), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (38, 24), (40, 20), (43, 12), (48, 11), (51, 12), (48, 5),
     (42, -2), (40, -8), (40, -15), (38, -20), (35, -24), (32, -29),
     (28, -33), (20, -35), (17, -32), (15, -27), (13, -20), (12, -15),
     (12, -10), (13, -5), (9, -1), (9, 4), (4, 6), (-2, 5), (-8, 5),
     (-13, 8), (-16, 12), (-17, 15), (-16, 20), (-15, 25), (-13, 28),
     (-10, 31)],
    [(44, -16), (47, -14), (50, -16), (49, -20), (47, -24), (45, -25),
     (44, -22), (43, -18)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (137, -35), (140, -38),
     (145, -38), (150, -37), (153, -31), (153, -27), (151, -24),
     (146, -19), (142, -15), (142, -11), (140, -17), (136, -15),
     (135, -12), (132, -11), (130, -12), (126, -14), (122, -17),
     (118, -20)],
    [(167, -45), (170, -43), (172, -41), (174, -39), (176, -37),
     (178, -37), (176, -39), (174, -41), (172, -43), (169, -46)],
    [(-45, 60), (-40, 64), (-32, 68), (-22, 70), (-20, 74), (-25, 78),
     (-35, 80), (-50, 78), (-58, 72), (-55, 65)],
]
PINS = {1: (30.5, 50.4), 2: (56.3, 26.6), 3: (125.8, 39.0),
        4: (-77.0, 38.9), 5: (12.5, 41.9), 6: (145.0, -37.8),
        7: (4.4, 50.9), 8: (-0.1, 51.5), 9: (151.2, -33.9),
        10: (-76.7, 39.0), 11: (-98.0, 39.5), 12: (-66.9, 10.5),
        13: (6.1, 46.2)}

def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, SEA)
    def proj(lon, lat):
        return (x + int((lon + 168) / 360 * w),
                y + int((84 - lat) / 140 * h))
    for ci, poly in enumerate(CONTINENTS):
        col = (226, 232, 226) if ci == 9 else LAND
        cv.poly([proj(lon, lat) for lon, lat in poly], col)
    for n, (lon, lat) in PINS.items():
        px, py = proj(lon, lat)
        cv.circle(px, py, 8, WHITE)
        cv.circle(px, py, 7, RED)
        s = str(n)
        draw_text(cv, "sansb11", px - text_w("sansb11", s) // 2, py - 6,
                  s, WHITE)

# ---------------------------------------------------------------- content
HEROES = [
    dict(n=1, cont="Europe", region="UKRAINE · WAR",
         head="Kyiv holds Day of Mourning",
         body="Kyiv observes mourning Friday after three days of Russian "
              "strikes killed 13+ in the capital, including four at the "
              "Obolon mall. Early Friday, Zelenskyy pressed allies for "
              "air defences.",
         why="Air-defence shortages leave cities exposed into winter.",
         src="KYIV INDEPENDENT · UNN", chip="CONFIRMED",
         scene=scene_kyiv),
    dict(n=2, cont="Asia", region="MIDDLE EAST · STRAIT OF HORMUZ",
         head="Iran claims tankers hit mines in Hormuz",
         body="Iran's IRGC says a tanker struck a naval mine in the "
              "strait, its third such claim in a week; no vessel was "
              "named and the claim is unverified. US officials called "
              "earlier claims false.",
         why="A fifth of world oil transits the strait; mine claims "
             "alone can move crude prices.",
         src="AL JAZEERA · REUTERS", chip="CLAIM", scene=scene_hormuz),
    dict(n=3, cont="Asia", region="NORTH KOREA · DIPLOMACY",
         head="Kim Jong Un returns home",
         body="KCNA said Kim crossed the border at dawn Friday aboard "
              "his armoured train, ending the first state visit by a "
              "North Korean leader in 44 years; Beijing called ties "
              "raised to a new stage.",
         why="A tighter Pyongyang-Beijing axis reshapes security "
             "across Northeast Asia.",
         src="KCNA · REUTERS · YONHAP", chip="OFFICIAL",
         scene=scene_kim),
]
CARDS = [
    dict(n=4, cont="North America", region="US · ECONOMY",
         head="Markets await US jobs report before Fed",
         body="Forecasts see ~92k new payrolls and a 4.1% jobless rate "
              "in the final labour read before the Fed's 9 Dec call.",
         src="BLS · CNBC", chip="TODAY", scene=scene_bank),
    dict(n=5, cont="Europe", region="ITALY · LABOUR",
         head="General strike halts rail, transit and schools in Italy",
         body="Grassroots unions stage a nationwide Friday walkout "
              "hitting high-speed rail, ports, schools and clinics.",
         src="EMBASSY · REUTERS", chip="CONFIRMED",
         scene=scene_strike),
    dict(n=6, cont="Oceania", region="AUSTRALIA · COURTS",
         head="Court rules Woolworths ran illusory discounts",
         body="A Federal Court judge found the grocer briefly raised "
              "prices before advertising 'Prices Dropped' deals.",
         src="REUTERS · ABC", chip="OFFICIAL", scene=scene_sale),
    dict(n=7, cont="Europe", region="EUROPE · CLIMATE",
         head="Extreme weather to cost Europe €112bn in 2026",
         body="An ECB-linked study says heatwaves, drought and floods "
              "cut output this year, rising to €304bn by 2030.",
         src="GUARDIAN · NATURE", chip="OFFICIAL", scene=scene_climate),
    dict(n=8, cont="Europe", region="ENGLAND · HEALTH",
         head="England flu admissions hit a record high",
         body="Flu patients averaged 3,834 a day — the highest ever "
              "for the season — as NHS hospitals strain.",
         src="GUARDIAN · NHS", chip="OFFICIAL", scene=scene_flu),
    dict(n=9, cont="Oceania", region="AUSTRALIA · WEATHER",
         head="Extreme heatwave bakes western Sydney past 40°C",
         body="The BoM warns of extreme heat and fire danger across "
              "NSW, Victoria, South Australia and WA.",
         src="BOM · GUARDIAN", chip="OFFICIAL", scene=scene_sydney),
    dict(n=10, cont="North America", region="US · JUSTICE",
         head="Ex-NS adviser John Bolton faces sentencing today",
         body="Bolton faces up to five years after his Espionage Act "
              "guilty plea.",
         src="DOJ · AL JAZEERA", chip="TODAY", scene=scene_bolton),
    dict(n=11, cont="Global", region="GLOBAL · MARKETS",
         head="Bitcoin steadies after quantum-warning rout",
         body="Bitcoin held above $51,000 Friday after Thursday's "
              "plunge to a 2024 low; experts call it an overreaction.",
         src="CNBC", chip="REPORTED", scene=scene_bitcoin),
    dict(n=12, cont="South America", region="VENEZUELA · AMERICAS",
         head="González returns from exile to Caracas",
         body="The 2024 vote winner returned to Caracas after two "
              "years in Spain, despite an arrest warrant.",
         src="AP · AL JAZEERA", chip="CONFIRMED", scene=scene_return),
    dict(n=13, cont="Europe", region="SWITZERLAND · CHESS",
         head="Gukesh trails Sindarov 3-5 entering Game 9",
         body="The Uzbek challenger holds White and a two-point lead "
              "in Geneva's World Chess final.",
         src="FIDE", chip="TODAY", scene=scene_chess),
]
ALSO = [
    ("US · ENERGY", "Trump signs law to speed energy builds", "AJ · ST", "North America"),
    ("S. KOREA", "Seoul shares open higher on chip gains", "YONHAP", "Asia"),
    ("AVIATION", "Korea fines 15 foreign airlines on fares", "YONHAP", "Asia"),
    ("AUSTRALIA", "Monash IVF hacked; patient data stolen", "ABC", "Oceania"),
    ("N. ZEALAND", "NZ to chair UAE talks on joining CPTPP", "RNZ", "Oceania"),
    ("S. ASIA", "Bangladesh urges India to start Ganga talks", "HINDU", "Asia"),
    ("MAGHREB", "UNESCO backs Algeria zellige, Morocco row", "AJ", "Africa"),
    ("GLOBAL", "UNDP 2026 report charts state of human progress", "UNDP", "Global"),
    ("EUROPE", "EU & France check ~670 Russian shadow ships", "FR DIPL.", "Europe"),
    ("AUSTRALIA", "Murdoch nephew quits after rape remarks", "BBC", "Oceania"),
    ("RUSSIA-US", "Moscow warns US over journalist held by ICE", "ST", "Europe"),
    ("INDONESIA", "Bali forum ends; Garuda inks eVTOL deal", "CAIXIN", "Asia"),
    ("FOOTBALL", "Japan v Colombia in U-17 World Cup last 16", "FIFA", "Global"),
    ("S. AFRICA", "U-17s open COSAFA Youth Games defence", "SAFA", "Africa"),
    ("LANGUAGE", "'Kaitiakitanga' named most beautiful word", "RNZ", "Oceania"),
    ("SINGAPORE", "StarHub sells Ensign stake to Temasek", "REUTERS", "Asia"),
]
NUMBERS = [
    ("13+", "1", "dead in Kyiv; city mourns"),
    ("13:30 UTC", "4", "US November jobs report due"),
    ("€112bn", "7", "Europe 2026 weather cost"),
    ("3,834", "8", "daily flu patients, England"),
    ("40–41°C", "9", "western Sydney heat peak"),
    ("5–3", "13", "Sindarov leads; Game 9"),
]
STRIP = ("Kyiv holds Day of Mourning · Iran claims Hormuz mine hit · "
         "Kim returns home · US Nov jobs due · Italy on strike · "
         "Sydney 40°C+ · Bolton sentencing · Chess Game 9 today")
DATECHECK = ("Jensen Huang Senate testimony (3 Dec) · India quota & "
             "parliament vote (3 Dec) · Europa Clipper Earth flyby "
             "(3 Dec) · Turkey M5.4 Çorum quake (3 Dec) · Nepal 3,915 "
             "missing declared dead (3 Dec) · EU Meta scam-ads finding "
             "(3 Dec) · Carney drops Canada 2030 target (3 Dec) · "
             "Spain vote (29 Nov)")

# ---------------------------------------------------------------- render
def chip(cv, x_right, y, name):
    tw = text_w("sansb11", name) + 12
    cv.rect(x_right - tw, y, tw, 15, CHIPCOL[name])
    draw_text(cv, "sansb11", x_right - tw + 6, y + 2, name, WHITE)

def hero(cv, st, x):
    y, w, h = 172, 330, 322
    cv.rect(x, y, w, h, WHITE)
    cv.frame(x, y, w, h, BORD)
    st["scene"](cv, x + 1, y + 1, w - 2, 124)
    pin(cv, x + 17, y + 17, st["n"])
    cy = y + 132
    draw_text(cv, "sansb11", x + 12, cy, st["region"], RED, 306)
    cy += 16
    lines = wrap("serif27", st["head"], 306)
    if len(lines) > 2:
        ISSUES.append(f"hero {st['n']} headline {len(lines)} lines")
    for ln in lines:
        draw_text(cv, "serif27", x + 12, cy, ln, INK)
        cy += 30
    cy += 2
    lines = wrap("sans12", st["body"], 306)
    if len(lines) > 4:
        ISSUES.append(f"hero {st['n']} body {len(lines)} lines")
    for ln in lines:
        draw_text(cv, "sans12", x + 12, cy, ln, INK)
        cy += 14
    cy += 4
    lw = text_w("sansb11", "WHY IT MATTERS ") + 3
    draw_text(cv, "sansb11", x + 12, cy, "WHY IT MATTERS", RED)
    words, lines, cur = st["why"].split(), [], ""
    limit = 306 - lw
    for wd in words:
        t = wd if not cur else cur + " " + wd
        if text_w("sans10", t) <= limit or not cur:
            cur = t
        else:
            lines.append(cur)
            cur, limit = wd, 306
    if cur:
        lines.append(cur)
    if len(lines) > 2:
        ISSUES.append(f"hero {st['n']} why {len(lines)} lines")
    for i, ln in enumerate(lines):
        dx = x + 12 + (lw if i == 0 else 0)
        draw_text(cv, "sans10", dx, cy + 1, ln, INK)
        cy += 13
    if cy > y + h - 24:
        ISSUES.append(f"hero {st['n']} overflow cy={cy - y}")
    draw_text(cv, "sans9", x + 12, y + h - 16, st["src"], GREY, 200)
    chip(cv, x + w - 12, y + h - 18, st["chip"])

def card(cv, st, x, y):
    w, h = 196, 174
    cv.rect(x, y, w, h, WHITE)
    cv.frame(x, y, w, h, BORD)
    st["scene"](cv, x + 1, y + 1, w - 2, 46)
    pin(cv, x + 13, y + 13, st["n"], r=7)
    cy = y + 52
    draw_text(cv, "sansb11", x + 8, cy, st["region"], RED, 180)
    cy += 14
    lines = wrap("serif16", st["head"], 180)
    if len(lines) > 3:
        ISSUES.append(f"card {st['n']} headline {len(lines)} lines")
    for ln in lines:
        draw_text(cv, "serif16", x + 8, cy, ln, INK)
        cy += 18
    cy += 2
    lines = wrap("sans10", st["body"], 180)
    if len(lines) > 3:
        ISSUES.append(f"card {st['n']} body {len(lines)} lines")
    for ln in lines:
        draw_text(cv, "sans10", x + 8, cy, ln, INK)
        cy += 12
    if cy > y + h - 18:
        ISSUES.append(f"card {st['n']} overflow cy={cy - y}")
    srcw = w - 20 - (text_w("sansb11", st["chip"]) + 12)
    draw_text(cv, "sans9", x + 8, y + h - 14, st["src"], GREY, srcw)
    chip(cv, x + w - 8, y + h - 16, st["chip"])

def render(cv):
    # masthead
    cv.rect(0, 0, 1024, 96, NAVY)
    draw_text(cv, "sansb13", 14, 9, "THE WORLD IN ONE DAY", GOLD)
    draw_right(cv, "sansb11", 1010, 11,
               "29 SOURCED STORIES · ALL SIX CONTINENTS · ALL TIMES UTC",
               (200, 212, 228))
    draw_text(cv, "serif56", 12, 27, "Friday 4 December 2026", WHITE)
    # red sub-headline strip
    cv.rect(0, 96, 1024, 24, RED)
    draw_center(cv, "sansb11", 512, 101, STRIP, WHITE, 1000)
    # numbers band
    cv.rect(0, 120, 1024, 1, BORD)
    cv.rect(0, 166, 1024, 1, BORD)
    draw_text(cv, "sansb13", 12, 126, "FRIDAY", RED)
    draw_text(cv, "sansb13", 12, 143, "IN NUMBERS", NAVY)
    for i, (val, fn, cap) in enumerate(NUMBERS):
        sx = (116, 240, 424, 575, 718, 868)[i]
        if i:
            cv.rect(sx - 9, 130, 1, 30, BORD)
        draw_text(cv, "sansb30", sx, 122, val, NAVY)
        draw_text(cv, "sansb11", sx + text_w("sansb30", val) + 2, 124,
                  fn, RED)
        draw_text(cv, "sans9", sx, 154, cap, INK, 142)
    # heroes and cards
    for i, st in enumerate(HEROES):
        hero(cv, st, 10 + i * 337)
    for i, st in enumerate(CARDS):
        card(cv, st, 10 + (i % 5) * 203, 500 + (i // 5) * 180)
    # bottom row: map + ALSO
    cv.rect(10, 860, 330, 118, WHITE)
    cv.frame(10, 860, 330, 118, BORD)
    draw_text(cv, "sansb11", 22, 866, "WHERE IT HAPPENED", NAVY)
    draw_right(cv, "sans9", 328, 868, "PINS 1-13", GREY)
    draw_map(cv, 16, 884, 318, 80)
    cv.rect(347, 860, 671, 118, WHITE)
    cv.frame(347, 860, 671, 118, BORD)
    draw_text(cv, "sansb13", 359, 864, "ALSO ON FRIDAY 4 DECEMBER", RED)
    draw_right(cv, "sans9", 1006, 867, "16 MORE SOURCED BRIEFS", GREY)
    for i, (tg, tx, src, _c) in enumerate(ALSO):
        cx = 359 + (i // 8) * 333
        ry = 880 + (i % 8) * 12
        tw = draw_text(cv, "sansb11", cx, ry, tg, RED) - cx
        sw = text_w("sans9", src)
        draw_text(cv, "sans10", cx + tw + 5, ry + 1, tx, INK,
                  320 - tw - sw - 9)
        draw_right(cv, "sans9", cx + 320, ry + 2, src, LGREY)
    # date check strip
    cv.rect(10, 982, 1004, 26, WHITE)
    cv.frame(10, 982, 1004, 26, RED)
    lab = "DATE CHECK — NOT 4 DECEMBER, LEFT OUT: "
    lw = draw_text(cv, "sansb11", 20, 984, lab, RED) - 20
    words, lines, cur = DATECHECK.split(), [], ""
    limit = 984 - lw
    for wd in words:
        t = wd if not cur else cur + " " + wd
        if text_w("sans10", t) <= limit or not cur:
            cur = t
        else:
            lines.append(cur)
            cur, limit = wd, 984
    if cur:
        lines.append(cur)
    if len(lines) > 2:
        ISSUES.append(f"datecheck {len(lines)} lines")
    if lines:
        draw_text(cv, "sans10", 20 + lw, 985, lines[0], INK)
    if len(lines) > 1:
        draw_text(cv, "sans10", 20, 996, lines[1], INK, 984)
    # footer
    draw_text(cv, "sans9", 10, 1013,
              "Every story above happened or was first reported on "
              "Friday 4 December 2026 (any time zone).", GREY, 560)
    key = [("CONFIRMED", "2+ outlets"), ("OFFICIAL", "authority"),
           ("REPORTED", "1 outlet"), ("CLAIM", "unverified"),
           ("TODAY", "scheduled")]
    pen = 1014
    for name, dfn in reversed(key):
        seg = name + " " + dfn
        wseg = text_w("sans9", seg) + 14
        pen -= wseg
        cv.rect(pen, 1014, 8, 8, CHIPCOL[name])
        draw_text(cv, "sans9", pen + 11, 1013, seg, INK)

def audit():
    ids = [s["n"] for s in HEROES] + [s["n"] for s in CARDS]
    if ids != list(range(1, 14)):
        ISSUES.append(f"main ids {ids}")
    if len(ALSO) != 16:
        ISSUES.append(f"ALSO count {len(ALSO)}")
    conts = ({s["cont"] for s in HEROES} | {s["cont"] for s in CARDS}
             | {a[3] for a in ALSO})
    need = {"Europe", "Asia", "North America", "South America",
            "Africa", "Oceania"}
    if not need <= conts:
        ISSUES.append(f"continents missing {need - conts}")
    for _v, fn, _c in NUMBERS:
        if int(fn) not in ids:
            ISSUES.append(f"number footnote {fn} has no story")

def main():
    cv = Canvas(W, H, CREAM)
    render(cv)
    audit()
    print(f"FIT-CHECK issues: {len(ISSUES)}")
    for s in ISSUES:
        print(" -", s)
    out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "."), 
                       "entry.png")
    with open(out, "wb") as fh:
        fh.write(png_bytes(cv.px, W, H))
    os.chmod(out, 0o644)
    print("wrote", out, os.path.getsize(out), "bytes")

if __name__ == "__main__":
    main()
