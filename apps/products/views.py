from django.core.paginator import Paginator
from django.db.models import Min, Q
from django.shortcuts import get_object_or_404, render

from apps.tracker.models import PriceAlert
from apps.wishlist.models import Wishlist

from .models import Category, Product, Seller

SORT_OPTIONS = {
    "new": ("-created_at", "Newest first"),
    "price_low": ("low", "Price: low to high"),
    "price_high": ("-low", "Price: high to low"),
    "rating": ("-rating", "Top rated"),
    "name": ("name", "Name (A–Z)"),
}


def _catalogue(request):
    """Shared filtering/sorting logic for the home and listing pages."""
    products = (Product.objects.select_related("category")
                .prefetch_related("prices__seller")
                .annotate(low=Min("prices__price")))

    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()
    seller_id = request.GET.get("seller", "").strip()
    min_price = request.GET.get("min", "").strip()
    max_price = request.GET.get("max", "").strip()
    sort = request.GET.get("sort", "new")

    if query:
        products = products.filter(Q(name__icontains=query) | Q(brand__icontains=query) |
                                   Q(description__icontains=query) | Q(category__name__icontains=query))
    if category_slug:
        products = products.filter(category__slug=category_slug)
    if seller_id.isdigit():
        products = products.filter(prices__seller_id=int(seller_id)).distinct()
    if min_price.isdigit():
        products = products.filter(low__gte=int(min_price))
    if max_price.isdigit():
        products = products.filter(low__lte=int(max_price))

    order = SORT_OPTIONS.get(sort, SORT_OPTIONS["new"])[0]
    products = products.order_by(order)

    return products, {
        "q": query, "category": category_slug, "seller": seller_id,
        "min": min_price, "max": max_price, "sort": sort,
    }


def home(request):
    products, filters = _catalogue(request)
    deals = sorted(
        Product.objects.select_related("category").prefetch_related("prices__seller")[:40],
        key=lambda p: -p.discount_percent)[:4]
    return render(request, "products/home.html", {
        "products": products[:8],
        "deals": deals,
        "categories": Category.objects.all(),
        "total_products": Product.objects.count(),
        "total_sellers": Seller.objects.count(),
        "filters": filters,
    })


def product_list(request):
    products, filters = _catalogue(request)
    paginator = Paginator(products, 9)
    page = paginator.get_page(request.GET.get("page"))

    querystring = request.GET.copy()
    querystring.pop("page", None)

    return render(request, "products/list.html", {
        "page_obj": page, "products": page.object_list,
        "categories": Category.objects.all(), "sellers": Seller.objects.all(),
        "filters": filters, "sort_options": SORT_OPTIONS,
        "querystring": querystring.urlencode(),
        "result_count": paginator.count,
    })


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("category").prefetch_related("prices__seller"), slug=slug)
    offers = product.prices.select_related("seller").order_by("price")
    history = product.history.order_by("recorded_at")

    in_wishlist = alert = None
    if request.user.is_authenticated:
        in_wishlist = Wishlist.objects.filter(user=request.user, product=product).exists()
        alert = PriceAlert.objects.filter(user=request.user, product=product).first()

    related = (Product.objects.filter(category=product.category).exclude(pk=product.pk)
               .select_related("category").prefetch_related("prices__seller")[:4])

    prices = [float(h.price) for h in history]
    return render(request, "products/detail.html", {
        "product": product, "offers": offers, "best": offers.first(),
        "in_wishlist": in_wishlist, "alert": alert, "related": related,
        "chart_labels": [h.recorded_at.strftime("%d %b") for h in history],
        "chart_values": prices,
        "saving": max(product.mrp - offers[0].price, 0) if offers else 0,
        "lowest_ever": min(prices) if prices else None,
        "highest_ever": max(prices) if prices else None,
    })


def compare(request, slug):
    """Side-by-side seller comparison for one product."""
    product = get_object_or_404(Product.objects.select_related("category"), slug=slug)
    offers = list(product.prices.select_related("seller").order_by("price"))
    best = offers[0] if offers else None
    rows = []
    for offer in offers:
        rows.append({
            "offer": offer,
            "extra": (offer.price - best.price) if best else 0,
            "is_best": best is not None and offer.pk == best.pk,
            "saving_vs_mrp": max(product.mrp - offer.price, 0),
        })
    return render(request, "products/compare.html", {
        "product": product, "rows": rows, "best": best,
        "seller_names": [o.seller.name for o in offers],
        "seller_prices": [float(o.price) for o in offers],
    })


def category_view(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = (Product.objects.filter(category=category).select_related("category")
                .prefetch_related("prices__seller").annotate(low=Min("prices__price")).order_by("low"))
    return render(request, "products/list.html", {
        "products": products, "page_obj": None, "category_obj": category,
        "categories": Category.objects.all(), "sellers": Seller.objects.all(),
        "filters": {"q": "", "category": slug, "seller": "", "min": "", "max": "", "sort": "price_low"},
        "sort_options": SORT_OPTIONS, "querystring": "", "result_count": products.count(),
    })
