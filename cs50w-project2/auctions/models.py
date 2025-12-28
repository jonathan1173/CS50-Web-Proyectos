from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    pass

class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Bid(models.Model):  
    bid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)  
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True, related_name="bids")  

    def __str__(self):
        return f"{self.user.username}: {self.bid_amount}"
    

class List(models.Model): 
    title = models.CharField(max_length=100)
    description = models.TextField()
    bid = models.ForeignKey(Bid, on_delete=models.CASCADE, null=True, blank=True, related_name="price_bids") 
    url = models.URLField(max_length=3000)
    activate = models.BooleanField(default=True)

    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True, related_name="listas")  
    category = models.ForeignKey(Category, on_delete=models.CASCADE, blank=True, null=True, related_name="listas")  
    watchers = models.ManyToManyField(User, blank=True, related_name="watch_lists")  

    def __str__(self):
        return f"Title: {self.title} | Price: {self.bid.bid_amount} | Categoria: {self.category.name} | User: {self.user.username}"

class Comment(models.Model):  
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True, related_name="comments")
    listing = models.ForeignKey(List, on_delete=models.CASCADE, blank=True, null=True, related_name="comments")
    comment = models.TextField(max_length=500)

    def __str__(self):
        return f"{self.user.username} commented on {self.listing.title}"
