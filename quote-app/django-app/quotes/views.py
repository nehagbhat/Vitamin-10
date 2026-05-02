from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Quote
import random
import json


# ============ TEMPLATE VIEWS (return HTML) ============
def home(request):
    quotes = list(Quote.objects.all())
    quote = random.choice(quotes) if quotes else None
    return render(request, "quotes/home.html", {"quote": quote})


def all_quotes(request):
    quotes = Quote.objects.all()
    return render(request, "quotes/all_quotes.html", {"quotes": quotes})


# ============ API VIEWS (return JSON) ============
def random_quote_api(request):
    quotes = list(Quote.objects.all())
    if not quotes:
        return JsonResponse({"error": "No quotes found"}, status=404)
    quote = random.choice(quotes)
    return JsonResponse({"id": quote.id, "text": quote.text, "author": quote.author})


@csrf_exempt
def quotes_api(request):
    if request.method == "GET":
        quotes = list(Quote.objects.values("id", "text", "author"))
        return JsonResponse(quotes, safe=False)

    if request.method == "POST":
        data = json.loads(request.body or "{}")
        quote = Quote.objects.create(
            text=data.get("text", ""),
            author=data.get("author", ""),
        )
        return JsonResponse(
            {"id": quote.id, "text": quote.text, "author": quote.author},
            status=201,
        )

    return JsonResponse({"error": "Method not allowed"}, status=405)


@csrf_exempt
def quote_detail_api(request, id):
    try:
        quote = Quote.objects.get(id=id)
    except Quote.DoesNotExist:
        return JsonResponse({"error": "Quote not found"}, status=404)

    if request.method == "GET":
        return JsonResponse({"id": quote.id, "text": quote.text, "author": quote.author})

    if request.method == "PUT":
        data = json.loads(request.body or "{}")
        quote.text = data.get("text", quote.text)
        quote.author = data.get("author", quote.author)
        quote.save()
        return JsonResponse({"id": quote.id, "text": quote.text, "author": quote.author})

    if request.method == "DELETE":
        quote.delete()
        return JsonResponse({"message": "Quote deleted successfully"})

    return JsonResponse({"error": "Method not allowed"}, status=405)
