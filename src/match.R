library(gfpop)
stopifnot(packageVersion("gfpop")=="1.1.2")
G=function(b,h)graph(Edge("B","B",K=h),Edge("P","P",K=h),Edge("B","P","up",penalty=b,K=h),Edge("P","B","down",penalty=0,K=h),StartEnd("B","B"))
x=readLines('inputs.txt')
out=file('matched.txt','w')
for(i in c(10001:length(x),1:10000)){
 fields=strsplit(x[i]," ",fixed=T)[[1]]
 v=as.numeric(fields[-1]);b=v[1];h=v[2];y=v[-(1:2)]
 path=function(r)paste(r,collapse=',')
 old='-'
 result=tryCatch({
 a=gfpop(y,G(b,h*h))
 m=rep(a$parameters,diff(c(0,a$changepoints)))
 valid=length(m)==length(y)&&all(a$states==rep(c('B','P'),length.out=length(a$states)))&&length(a$states)%%2==1&&all(diff(a$parameters)*rep(c(1,-1),length.out=length(a$parameters)-1)>=-1e-7)
 paste(path(a$changepoints),sprintf('%.16g',a$globalCost),sprintf('%.16g',sum(pmin((y-m)^2,h*h))),valid,path(a$parameters))
 },error=function(e)'ERR NA NA FALSE NA')
 cat(i,old,result,'\n',file=out)
 if(i%%250==0)flush(out)
}
close(out)
