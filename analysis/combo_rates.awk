BEGIN{FS=","}
NR==1{for(i=1;i<=NF;i++){gsub(/\r/,"",$i);c[$i]=i};next}
{gsub(/\r/,"")
a=$c["Age"]+0; ab=(a<30?"0~29":a<40?"1_30s":a<50?"2_40s":a<60?"3_50s":"4_60+")
g=$c["Gender"]; geo=$c["Geography"]; act=int($c["IsActiveMember"]+0.5); p=int($c["NumOfProducts"]+0.5); pb=(p>=3?"3+":p)
bal=($c["Balance"]+0==0?"zero":"pos"); t=int($c["Tenure"]+0.5); tb=(t<=1?"0-1":t<=4?"2-4":t<=7?"5-7":"8-10")
e=$c["Exited"]+0
k["GA|"g"|"ab]++; x["GA|"g"|"ab]+=e
k["GG|"geo"|"g]++; x["GG|"geo"|"g]+=e
k["AA|"act"|"ab]++; x["AA|"act"|"ab]+=e
k["PA|"act"|"pb]++; x["PA|"act"|"pb]+=e
k["AP|"pb"|"ab]++; x["AP|"pb"|"ab]+=e
k["GeoA|"geo"|"ab]++; x["GeoA|"geo"|"ab]+=e
k["GB|"geo"|"bal]++; x["GB|"geo"|"bal]+=e
k["PG|"g"|"pb]++; x["PG|"g"|"pb]+=e
k["GGA|"geo"|"g"_"act]++; x["GGA|"geo"|"g"_"act]+=e
k["GAA|"g"_"act"|"ab]++; x["GAA|"g"_"act"|"ab]+=e
k["TA|"act"|"tb]++; x["TA|"act"|"tb]+=e
k["BP|"bal"|"pb]++; x["BP|"bal"|"pb]+=e
}
END{for(z in k) printf "%s\t%d\t%d\t%.1f\n", z,k[z],x[z],100*x[z]/k[z]}
