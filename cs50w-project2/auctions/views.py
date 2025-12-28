from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse

from .models import User, List, Category, Bid, Comment


def index(request):
    activateList = List.objects.filter(activate = True)
    category = Category.objects.all()
    return render(request, "auctions/index.html",{
        "activateList":activateList,
        "categorys":category
        })



def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html")


def create(request):
    if request.method == "GET":
        category = Category.objects.all()
        return render(request, "auctions/create.html", {
            "categoryList": category,
        })

    else:
        title = request.POST["title"]
        description = request.POST["description"]
        price = request.POST["price"]
        url = request.POST["url"]
        category = request.POST["category"]
        currentUser = request.user
                
        category_instance = Category.objects.get(pk=category)

        # Crear y guardar la oferta
        bid_instance = Bid(bid_amount=price, user=currentUser)
        bid_instance.save()  

       
        listing = List(
            title=title,
            description=description,
            bid=bid_instance, 
            url=url,
            category=category_instance,
            user=currentUser
        )
        listing.save()  

        return HttpResponseRedirect(reverse('index'))
    

def filterCategory(request):
    categorys = Category.objects.all() 
    if request.method == "POST":
        if request.POST.get("reset") == "none":
            activateList = List.objects.filter(activate=True)
            categoriaActual = None
        else:
            categoryActual = request.POST.get("category")
            
            category = Category.objects.get(pk=categoryActual)
            activateList = List.objects.filter(activate=True, category=category)
            categoriaActual = categoryActual
                
        return render(request, "auctions/index.html", {
            "activateList": activateList,
            "categorys": categorys,
            "categoriaActual": categoriaActual,
        })
    else:
        activateList = List.objects.filter(activate=True)
        return render(request, "auctions/index.html", {
            "activateList": activateList,
            "categorys": categorys,
        })

# Vista de detalles del la subasta
def listing(request, id):
    listaDetails = List.objects.get(pk=id)
    isListWatch  = request.user in listaDetails.watchers.all()
    allComment = Comment.objects.filter(listing=listaDetails)
    isOwner = request.user.username == listaDetails.user.username
    return render (request, "auctions/listing.html",{
        'dataList':listaDetails,
        'isListWatch':isListWatch,
        'allComments':allComment,
        'esDueno':isOwner
        })


def addList(request, id):
    listData = List.objects.get(pk=id)
    currentUser = request.user
    listData.watchers.add(currentUser)
    return HttpResponseRedirect(reverse("listing", args=(id,)))


def removeList(request, id):
    listData = List.objects.get(pk=id)
    currentUser = request.user
    listData.watchers.remove(currentUser)
    return HttpResponseRedirect(reverse("listing", args=(id,)))


def viewsWatch(request):
    currentUser = request.user
    listing = currentUser.watch_lists.all()
    
    return render(request, "auctions/watchlist.html",{
        'list':listing
        })


def close(request,id ):
    listaDetails = List.objects.get(pk=id)
    listaDetails.activate = False
    listaDetails.save()
    isOwner = request.user.username == listaDetails.user.username
    return render (request, "auctions/listing.html",{
        'dataList':listaDetails,
        'esDueno':isOwner,
        'message':"la subasta se cerro",
        'update':True, 
        })


def addBids(request, id):
    newBid = request.POST.get('newBid')
    listData = List.objects.get(pk=id)
    esDueno = request.user.username == listData.user.username

    if not newBid or not newBid.isdigit():
        return render(request, "auctions/listing.html", {
            'dataList': listData,
            'message': "Por favor, ingresa una oferta válida.",
            'update': False,
            'esDueno': esDueno,
        })

    newBid = int(newBid)
    if listData.bid is None or newBid > listData.bid.bid_amount:
        updateBid = Bid(user=request.user, bid_amount=newBid)
        updateBid.save()

        listData.bid = updateBid
        listData.save()

        return render(request, "auctions/listing.html", {
            'dataList': listData,
            'message': "Oferta realizada con éxito.",
            'update': True,
            'esDueno': esDueno,
        })
    else:
        return render(request, "auctions/listing.html", {
            'dataList': listData,
            'message': "La oferta debe ser mayor a la oferta actual.",
            'update': False,
            'esDueno': esDueno,
        })


def addComment(request,id):
    currentUser = request.user
    listingData = List.objects.get(pk=id)
    mensaje = request.POST['newComment']
    newComment = Comment(
        user=currentUser,
        listing=listingData,
        comment= mensaje
        )
    newComment.save()
    return HttpResponseRedirect(reverse("listing", args =(id,)) )
