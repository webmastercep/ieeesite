from django.shortcuts import render
from .models import Photo,Poster,Event,Blog,GeneralBody,ComSoc,WIE,CS,SPS

# Create your views here.

def home(request):
    poster = Poster.objects.all().order_by('-id')
    photo = Photo.objects.all().order_by('-id')
    return render(request,"index.html",{'photo':photo,'poster':poster})




def events(request):
    event = Event.objects.all().order_by('-id')
    return render(request,"events.html",{'event':event})

def eventdetails(request,ev_id):
    event = Event.objects.get(id=ev_id)
    return render(request,"eventdetail.html",{'event':event})

def blog(request):
    blog = Blog.objects.all().order_by('-id')
    return render(request,"blog.html",{'blog':blog})

def showblog(request,bl_id):
    blog = Blog.objects.get(id=bl_id)
    return render(request,"showblog.html",{'blog':blog})

def execom(request):
    gb = GeneralBody.objects.all().order_by('order_number')
    comsoc = ComSoc.objects.all().order_by('order_number')
    wie = WIE.objects.all().order_by('order_number')
    cs = CS.objects.all().order_by('order_number')
    sps = SPS.objects.all().order_by('order_number')
    return render(request,"execom.html",{'gb':gb,'comsoc':comsoc,'wie':wie,'cs':cs ,'sps':sps})

def warn(request):
    return render(request,"construct.html")