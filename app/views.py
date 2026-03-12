from django.shortcuts import render, get_object_or_404
from .models import *
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from .models import UserFileLink
from django.http import JsonResponse
from django.db.models import Max, Min, Avg, Count, StdDev, F
from django.utils.timezone import now
from django.db.models.functions import TruncMonth
from .models import Commodity, Market, Currency, PriceEntry
from datetime import date, timedelta
import calendar
from django.http import JsonResponse
from django.db.models import Avg
from django.db.models.functions import TruncDate
from datetime import date, timedelta
from .models import PriceEntry
from django.db.models import Max
from django.shortcuts import render
from .models import Commodity
import pprint
import pandas as pd
from datetime import datetime
from django.shortcuts import render
from django.views import View
from django.http import JsonResponse
from django.http import JsonResponse
from .models import PriceEntry, Commodity
from datetime import datetime
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.shortcuts import render
from django.http import JsonResponse
from .models import Commodity, PriceEntry, Market
from django.db.models import F
from django.views.decorators.csrf import csrf_exempt
import datetime

    # 1. Load filters
from django.db.models import F, Value, Func
from django.db.models.functions import Concat

from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.db.models import Count, Q
from .models import PriceEntry, Market, Commodity
from datetime import datetime



from django.http import JsonResponse
from .models import Commodity, Market




from django.http import JsonResponse
from django.db.models import Q, Count
from datetime import datetime, timedelta
from .models import Commodity, Market, PriceEntry


from django.http import JsonResponse
from django.shortcuts import render
from .models import Market, PriceEntry, Commodity
from django.db.models import Q
import datetime

def mapn(request):
    commodities = Commodity.objects.all()
    
    formatted_commodities = []
    for c in commodities:
        display_name = f"{c.name} - {c.unit}" if c.unit else c.name
        formatted_commodities.append({
            "id": c.id,
            "name": display_name
        })
        
    return render(request, 'dashboard/applications/sitemap.html', {'commodities': commodities})

def filtered_market_data(request):
    commodity_id = request.GET.get('commodity_id')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    print([commodity_id,start_date,end_date])

    # try:
    #     start_date = datetime.datetime.strptime(start_date, '%Y-%m-%d').date()
    #     end_date = datetime.datetime.strptime(end_date, '%Y-%m-%d').date()
    # except:
    #     return JsonResponse([], safe=False)
    print(start_date)

    price_entries = PriceEntry.objects.filter(
        available=True,
        commodity__id=commodity_id,
        date_of_interview__range=(start_date, end_date)
    ).select_related('market').distinct()
    
    for x in price_entries:
        print('this sis ' + str(x.market))
    markets = []
    for entry in price_entries:
        market = entry.market
        print('this is ' + str(market))
        if market.latitude and market.longitude:
            print(market.latitude)
            markets.append({
                "name": market.name,
                "latitude": market.latitude,
                "longitude": market.longitude,
                "classification": market.classification or "Unknown"
            })

    return JsonResponse(markets, safe=False)


def chart_data(request):
    chart_type = request.GET.get('chartType')
    commodity_id = request.GET.get('commodity_id')
    market_id = request.GET.get('market_id')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    print( 'this is' + str(commodity_id))
    # Default date range: last 3 months
    if not start_date or not end_date:
        end_date = datetime.today().date()
        start_date = end_date - timedelta(days=90)
    else:
        start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_date, "%Y-%m-%d").date()

    entries = PriceEntry.objects.filter(date_of_interview__range=(start_date, end_date))



    if chart_type == 'filters':
        commodities = list(Commodity.objects.values('id', 'name', 'unit'))
        markets = list(Market.objects.values('id', 'name'))

        # Combine name and unit in Python
        for c in commodities:
            c['name'] = f"{c['name']} ({c['unit']})"
            del c['unit']  # optional: remove 'unit' field if not needed in response

        return JsonResponse({'commodities': commodities, 'markets': markets})
    # 2. Markets where a commodity is available
    elif chart_type == 'markets_for_commodity' and commodity_id:
        data = []
        market_entries = entries.filter(commodity__id=commodity_id, available=True)

        grouped = {}
        for entry in market_entries:
            key = f"{entry.market.name} ({entry.market.district}, {entry.market.province})"
            print(key)
            grouped.setdefault(key, []).append(str(entry.date_of_interview))

        for market, dates in grouped.items():
            data.append({'market': market, 'dates': dates})

        return JsonResponse(data, safe=False)

    # 3. Commodities available in a market
    elif chart_type == 'commodities_in_market' and market_id:
        data = []
        market_entries = entries.filter(market_id=market_id, available=True)

        grouped = {}
        for entry in market_entries:
            key = entry.commodity.name
            grouped.setdefault(key, []).append(str(entry.date_of_interview))

        for commodity, dates in grouped.items():
            data.append({'commodity': commodity, 'dates': dates})

        return JsonResponse(data, safe=False)

    # 4. Availability trend over time
    elif chart_type == 'availability_trend' and commodity_id and market_id:
        trend_entries = entries.filter(commodity__id=commodity_id, market_id=market_id)
        data = [
            {'date': str(e.date_of_interview), 'available': e.available}
            for e in trend_entries.order_by('date_of_interview')
        ]
        return JsonResponse(data, safe=False)

    # 5. Classification of availability
    elif chart_type == 'availability_classification' and commodity_id:
        market_counts = entries.filter(commodity__id=commodity_id).values('market').annotate(
            total=Count('id'),
            available_count=Count('id', filter=Q(available=True))
        )

        classifications = {
            'Readily Available': 0,
            'Sporadically Available': 0,
            'Limited Availability': 0,
            'Not Available': 0,
        }

        for m in market_counts:
            availability_ratio = m['available_count'] / m['total'] if m['total'] else 0
            if availability_ratio >= 0.8:
                classifications['Readily Available'] += 1
            elif availability_ratio >= 0.4:
                classifications['Sporadically Available'] += 1
            elif availability_ratio > 0:
                classifications['Limited Availability'] += 1
            else:
                classifications['Not Available'] += 1

        return JsonResponse(classifications)

    else:
        return JsonResponse({'error': 'Invalid chartType or parameters.'}, status=400)


def get_filter_options(request):
    commodities = Commodity.objects.all().values("id", "name", "unit")
    markets = Market.objects.all().values("id", "name", "district", "province")

    commodity_options = [
        {
            "id": c["id"],
            "label": f"{c['name']} ({c['unit']})" if c["unit"] else c["name"]
        }
        for c in commodities
    ]

    market_options = [
        {
            "id": m["id"],
            "label": f"{m['name']} ({m['district']}, {m['province']})"
        }
        for m in markets
    ]

    return JsonResponse({
        "commodities": commodity_options,
        "markets": market_options
    })

def availability_chart_data(request):
    # Get filters
    commodity_id = request.GET.get("commodity")
    market_id = request.GET.get("market")
    availability = request.GET.get("availability")
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")

    filters = Q()

    if commodity_id:
        filters &= Q(commodity_id=commodity_id)
    if market_id:
        filters &= Q(market_id=market_id)
    if availability in ["true", "false"]:
        filters &= Q(available=(availability == "true"))
    if start_date:
        filters &= Q(date_of_interview__gte=start_date)
    if end_date:
        filters &= Q(date_of_interview__lte=end_date)

    entries = PriceEntry.objects.filter(filters)

    # Bar Chart: Count per market grouped by availability
    bar_data = (
        entries.values("market__name", "available")
        .annotate(count=Count("id"))
        .order_by("market__name")
    )

    bar_chart = {}
    for row in bar_data:
        market = row["market__name"]
        status = "Available" if row["available"] else "Unavailable"
        if market not in bar_chart:
            bar_chart[market] = {"Available": 0, "Unavailable": 0}
        bar_chart[market][status] = row["count"]

    # Pie Chart: Availability % per commodity (for selected commodity only)
    pie_data = {"Available": 0, "Unavailable": 0}
    if commodity_id:
        pie_entries = entries.values("available").annotate(count=Count("id"))
        for row in pie_entries:
            pie_data["Available" if row["available"] else "Unavailable"] = row["count"]

    # Line Chart: Availability over time
    time_data = (
        entries.values("date_of_interview", "available")
        .annotate(count=Count("id"))
        .order_by("date_of_interview")
    )

    line_chart = {}
    for row in time_data:
        date = row["date_of_interview"].strftime("%Y-%m-%d")
        status = "Available" if row["available"] else "Unavailable"
        if date not in line_chart:
            line_chart[date] = {"Available": 0, "Unavailable": 0}
        line_chart[date][status] = row["count"]

    # Heatmap Matrix
    heatmap = (
        entries.values("market__name", "date_of_interview", "available")
        .annotate(count=Count("id"))
        .order_by("market__name", "date_of_interview")
    )

    heatmap_matrix = []
    for row in heatmap:
        heatmap_matrix.append({
            "market": row["market__name"],
            "date": row["date_of_interview"].strftime("%Y-%m-%d"),
            "available": row["available"],
            "count": row["count"]
        })

    return JsonResponse({
        "bar_chart": bar_chart,
        "pie_chart": pie_data,
        "line_chart": line_chart,
        "heatmap_data": heatmap_matrix
    })


@csrf_exempt
def price_data_api(request):
    commodity_id = request.GET.get('commodity')
    market_id = request.GET.get('market')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    print([commodity_id,market_id,start_date,end_date])
    entries = PriceEntry.objects.all()
    
    # for x in entries:
    #     print(x.commodity)
  
    if commodity_id:
        entries = entries.filter(commodity__id=commodity_id)
        print(list(entries))
    if market_id:
        entries = entries.filter(market_id=market_id)
        print(entries)
    if start_date and end_date:
        entries = entries.filter(date_of_interview__range=[start_date, end_date])

    entries = entries.order_by('date_of_interview')
    
    print(list(entries))

    data = {}
    for entry in entries:
        date_str = entry.date_of_interview.strftime('%Y-%m-%d')
        if date_str not in data:
            data[date_str] = {'usd': None, 'zig': None}
        data[date_str]['usd'] = float(entry.price_usd or 0)
        data[date_str]['zig'] = float(entry.price_zig or 0)
        
    print(data)
    # sort by date and separate into two lists
    dates = sorted(data.keys())
    usd_prices = [data[d]['usd'] for d in dates]
    zig_prices = [data[d]['zig'] for d in dates]

    return JsonResponse({
        'dates': dates,
        'usd': usd_prices,
        'zig': zig_prices
    })


def logout_view(request):
    logout(request)
    return redirect('login') 

def map_view(request):
    commodities = Commodity.objects.all()
    return render(request, "map.html", {"commodities": commodities})

# views.py

def district_availability(request):
    commodity_name = request.GET.get("commodity")
    start = request.GET.get("start")
    end = request.GET.get("end")
    
    print(commodity_name)

    try:
        commodity = Commodity.objects.get(id=commodity_name)
    except Commodity.DoesNotExist:
        return JsonResponse({})

    entries = PriceEntry.objects.filter(
        commodity=commodity,
        date_of_interview__range=[start, end]
    )

    status_map = {}
    for entry in entries:
        print("this is the " +  str(entry))
        district = entry.market.district.strip().lower()  # normalize
        print(district)
        # If available=True, mark as 'available'
        if district not in status_map or entry.available:
            status_map[district] = "available" if entry.available else "unavailable"
            print(status_map.keys)

    return JsonResponse(status_map)



class MarketDataImportView(View):
    def get(self, request):
        return render(request, 'upload.html')  # Simple form for file upload

    def post(self, request):
        uploaded_file = request.FILES.get('data_file')
        if not uploaded_file:
            return JsonResponse({'status': 'error', 'message': 'No file uploaded.'}, status=400)

        file_ext = uploaded_file.name.split('.')[-1].lower()

        try:
            if file_ext == 'csv':
                df = pd.read_csv(uploaded_file)
            elif file_ext in ['xls', 'xlsx']:
                df = pd.read_excel(uploaded_file)
            elif file_ext == 'json':
                df = pd.read_json(uploaded_file)
            else:
                return JsonResponse({'status': 'error', 'message': 'Unsupported file type.'}, status=400)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': f'Failed to read file: {str(e)}'}, status=400)

        # Begin data processing logic (same as your management command, adapted for df.iterrows())
        commodity_definitions = {
            'Maize Meal - 5kg': ('Maize Meal - 5kg', '5kg'),
            'Maize Meal - 10kg': ('Maize Meal - 10kg', '10kg'),
            'Maize Meal - 12.5kg': ('Maize Meal - 12.5kg', '12.5kg'),
            'Maize Meal - 20kg': ('Maize Meal - 20kg', '20kg'),
            'Maize Grain - 20L (Bucket)': ('Maize Grain - 20L (Bucket)', '20L'),
            'Vegetable Oil - 2L': ('Vegetable Oil', '2L'),
            'Sugar Beans - 500g': ('Sugar Beans', '500g'),
            'Sugar Beans - 1kg': ('Sugar Beans', '1kg'),
            'Rice - 2kg': ('Rice', '2kg'),
            'Sugar - 2kg': ('Sugar', '2kg'),
            'Flour - 2kg': ('Flour', '2kg'),
            'Kapenta - 500g': ('Kapenta', '500g'),
            'Washing Soap - 1kg bar': ('Washing Soap', '1kg bar'),
            'Sanitary Pads - pack of 10': ('Sanitary Pads', 'pack of 10'),
        }

        livestock_types = ['cattle', 'goat', 'chicken']
        inserted_rows = 0

        for _, row in df.iterrows():
            enumerator_name = row.get('Name of Enumerator?') or row.get('Enumerator')
            if not enumerator_name:
                continue
            enumerator, _ = Enumerator.objects.get_or_create(name=enumerator_name.strip())

            market_name = row.get('Name of Sentinel Market?')
            district = row.get('District')
            province = row.get('Province')
            classification = row.get('Sentinel Market classification?')
            latitude = row.get('Date of interview (Location Answered) (latitude)')
            longitude = row.get('Date of interview (Location Answered) (longitude)')

            if not market_name or not district or not province:
                continue

            try:
                latitude = float(latitude) if latitude else None
                longitude = float(longitude) if longitude else None
            except ValueError:
                latitude = longitude = None

            market, _ = Market.objects.get_or_create(
                name=market_name.strip(),
                defaults={
                    'district': district.strip(),
                    'province': province.strip(),
                    'classification': classification.strip() if classification else '',
                    'latitude': latitude,
                    'longitude': longitude,
                }
            )

            try:
                date_str = row.get('Date of interview')
                date_of_interview = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else None
            except Exception:
                date_of_interview = None

            if not date_of_interview:
                continue

            for key, (commodity_name, unit) in commodity_definitions.items():
                available = str(row.get(f"{key} - Available in this Market", '')).strip().lower() in ['yes', 'true', '1']
                price_usd = pd.to_numeric(row.get(f"{key} - Price (USD)", ''), errors='coerce')
                price_zig = pd.to_numeric(row.get(f"{key} - Price (ZIG)", ''), errors='coerce')

                if available or not pd.isna(price_usd) or not pd.isna(price_zig):
                    commodity = Commodity.objects.get(name=commodity_name, unit=unit)
                    PriceEntry.objects.create(
                        market=market,
                        commodity=commodity,
                        enumerator=enumerator,
                        date_of_interview=date_of_interview,
                        available=available,
                        price_usd=price_usd if not pd.isna(price_usd) else None,
                        price_zig=price_zig if not pd.isna(price_zig) else None,
                    )
                    inserted_rows += 1

            for animal in livestock_types:
                price_usd = pd.to_numeric(row.get(f"{animal.capitalize()} - Price (USD)", ''), errors='coerce')
                price_zig = pd.to_numeric(row.get(f"{animal.capitalize()} - Price (ZIG)", ''), errors='coerce')
                if not pd.isna(price_usd) or not pd.isna(price_zig):
                    LivestockPrice.objects.create(
                        market=market,
                        enumerator=enumerator,
                        date_of_interview=date_of_interview,
                        animal_type=animal,
                        price_usd=price_usd if not pd.isna(price_usd) else None,
                        price_zig=price_zig if not pd.isna(price_zig) else None,
                    )

            methods = row.get('Acceptable payment method in this market? (you can select more than one)', '')
            for method in str(methods).split(','):
                if method.strip():
                    PaymentMethod.objects.create(
                        market=market,
                        date_of_interview=date_of_interview,
                        method=method.strip(),
                    )

            restriction_types = ['No restriction', 'Limited quantity per person', 'Only available to selected buyers']
            restrictions_commodities = ['Maize Grain', 'Maize Meal', 'Vegetable Oil', 'Sugar Beans', 'Sugar']
            for commodity_name in restrictions_commodities:
                for restriction in restriction_types:
                    col_name = f"{commodity_name} - {restriction}"
                    if str(row.get(col_name, '')).strip().lower() in ['yes', 'true', '1']:
                        commodity = Commodity.objects.filter(name__icontains=commodity_name).first()
                        if commodity:
                            PurchaseRestriction.objects.create(
                                market=market,
                                commodity=commodity,
                                date_of_interview=date_of_interview,
                                restriction_type=restriction,
                            )

        return JsonResponse({'status': 'success', 'message': f'Import completed. {inserted_rows} entries added.'})


def get_time_range(option):
    today = date.today()
    if option == "1m":
        return today - timedelta(days=30), today
    elif option == "6m":
        return today - timedelta(days=180), today
    elif option == "1y":
        return today - timedelta(days=365), today
    elif option == "2y":
        return today - timedelta(days=730), today
    return None, None

def resolve_date_range(request):
    range_option = request.GET.get('range')
    if range_option and range_option != "custom":
        return get_time_range(range_option)
    
    start = request.GET.get("start_date")
    end = request.GET.get("end_date")
    return start, end


def site_prices_view(request):
    commodity_id = request.GET.get("commodity_id")
    start, end = resolve_date_range(request)

    qs = PriceEntry.objects.filter(date__range=[start, end])
    if commodity_id:
        qs = qs.filter(commodity_id=commodity_id)

    results = qs.values(
        "market__name",
        "market__district",
        "market__province"
    ).annotate(
        avg_price=Avg("price")
    )

    return JsonResponse(list(results), safe=False)




from django.http import JsonResponse
from .models import Commodity, Market

def dropdown_data(request):
    commodities = list(
        Commodity.objects.all().values('id', 'name', 'unit')
    )
    
    # Merge name and unit in a display-friendly way
    formatted_commodities = []
    for c in commodities:
        display_name = f"{c['name']} - {c['unit']}" if c['unit'] else c['name']
        formatted_commodities.append({
            'id': c['id'],
            'name': display_name
        })

    markets = list(
        Market.objects.values('id', 'name', 'province', 'district')
    )

    return JsonResponse({
        'commodities': formatted_commodities,
        'markets': markets
    })

    
from django.http import JsonResponse
from datetime import datetime
from .models import PriceEntry

def price_trend(request):
    commodity_id = request.GET.get("commodity")
    market_id = request.GET.get("market")
    province = request.GET.get("province")
    district = request.GET.get("district")
    print([commodity_id, market_id, province, district])

    if not all([commodity_id, market_id, province, district]):
        return JsonResponse({"error": "Missing required parameters."}, status=400)

    # Filter based on commodity, market, province, and district
    entries = PriceEntry.objects.filter(
        commodity_id=commodity_id,
        market_id=market_id,
        market__province=province,
        market__district=district
    )

    # Group by date
    grouped = {}
    for entry in entries:
        date_key = entry.date_of_interview.strftime("%Y-%m-%d")
        grouped.setdefault(date_key, []).append(entry.price_usd)

    labels = sorted(grouped.keys())
    data = [int(sum(prices) / len(prices)) for date, prices in sorted(grouped.items())]

    return JsonResponse({
        "labels": labels,
        "data": data
    })


def price_trend_view(request):
    commodity_id = request.GET.get("commodity_id")
    market_id = request.GET.get("market_id")
    start_str = request.GET.get("start_date")
    end_str = request.GET.get("end_date")

    try:
        start = datetime.strptime(start_str, "%Y-%m-%d").date()
        end = datetime.strptime(end_str, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return JsonResponse({"error": "Invalid date format. Use YYYY-MM-DD."}, status=400)

    if not all([commodity_id, market_id, start, end]):
        return JsonResponse({"error": "Missing required parameters."}, status=400)

    # Basic filter
    entries = PriceEntry.objects.filter(
        commodity_id=commodity_id,
        market_id=market_id,
        date_of_interview__range=(start, end)
    )

    # Truncate in Python
    grouped = {}
    for entry in entries:
        date_key = entry.date_of_interview.strftime("%Y-%m-%d")
        grouped.setdefault(date_key, []).append(entry.price_usd)

    labels = sorted(grouped.keys())
    data = [int(sum(prices) / len(prices)) for date, prices in sorted(grouped.items())]
    
    
    print(labels)
    print(data)
    return JsonResponse({
        "labels": labels,
        "data": data})



def choropleth_map_data(request):
    commodity_id = request.GET.get("commodity_id")
    start, end = resolve_date_range(request)

    qs = PriceEntry.objects.filter(
        commodity_id=commodity_id,
        date__range=[start, end]
    ).values(
        "market__province"
    ).annotate(
        avg_price=Avg("price")
    )

    data = []
    for item in qs:
        data.append({
            "province": item["market__province"],
            "avg_price": float(item["avg_price"])
        })

    return JsonResponse(data, safe=False)



def bubble_map_data(request):
    commodity_id = request.GET.get("commodity_id")
    start, end = resolve_date_range(request)

    qs = PriceEntry.objects.filter(
        commodity_id=commodity_id,
        date__range=[start, end]
    ).values(
        "market__name",
        "market__latitude",
        "market__longitude",
        "market__district",
        "market__province"
    ).annotate(
        avg_price=Avg("price")
    )

    data = []
    for item in qs:
        data.append({
            "market": item["market__name"],
            "district": item["market__district"],
            "province": item["market__province"],
            "lat": item["market__latitude"],
            "lng": item["market__longitude"],
            "avg_price": float(item["avg_price"]),
            "radius": float(item["avg_price"]) * 2  # Scale factor
        })

    return JsonResponse(data, safe=False)



def marker_map_data(request):
    commodity_id = request.GET.get("commodity_id")

    latest_date = PriceEntry.objects.latest('date').date

    entries = PriceEntry.objects.filter(
        commodity_id=commodity_id,
        date=latest_date
    ).select_related("market", "commodity", "currency")

    data = []
    for entry in entries:
        data.append({
            "market": entry.market.name,
            "district": entry.market.district,
            "province": entry.market.province,
            "lat": entry.market.latitude,
            "lng": entry.market.longitude,
            "price": float(entry.price),
            "currency": entry.currency.code
        })

    return JsonResponse(data, safe=False)


def get_dashboard_data(request):
    today = date.today()
    first_day_this_month = today.replace(day=1)
    first_day_last_month = (first_day_this_month - timedelta(days=1)).replace(day=1)
    last_day_last_month = first_day_this_month - timedelta(days=1)

    # Latest date with price entry
    latest_entry = PriceEntry.objects.latest('date_of_interview')
    latest_date = latest_entry.date_of_interview

    # Most expensive commodity today
    max_today = PriceEntry.objects.filter(date_of_interview=latest_date).order_by('-price_usd').first()

    # Least expensive commodity today
    min_today = PriceEntry.objects.filter(date_of_interview=latest_date).order_by('price_usd').first()

    # Average price this month
    avg_price_this_month = PriceEntry.objects.filter(date_of_interview__gte=first_day_this_month).aggregate(avg=Avg('price_usd'))['avg']

    # Monthly price change (%)
    avg_this_month = PriceEntry.objects.filter(date_of_interview__gte=first_day_this_month).aggregate(avg=Avg('price_usd'))['avg'] or 0
    avg_last_month = PriceEntry.objects.filter(date_of_interview__range=[first_day_last_month, last_day_last_month]).aggregate(avg=Avg('price_usd'))['avg'] or 0
    if avg_last_month > 0:
        monthly_change = ((avg_this_month - avg_last_month) / avg_last_month) * 100
    else:
        monthly_change = 0

    # Commodity with highest price rise
    commodity_rise = None
    rise_amount = float('-inf')
    for commodity in Commodity.objects.all():
        this_month_avg = PriceEntry.objects.filter(commodity=commodity, date_of_interview__gte=first_day_this_month).aggregate(avg=Avg('price_usd'))['avg'] or 0
        last_month_avg = PriceEntry.objects.filter(commodity=commodity, date_of_interview__range=[first_day_last_month, last_day_last_month]).aggregate(avg=Avg('price_usd'))['avg'] or 0
        if last_month_avg > 0:
            rise = ((this_month_avg - last_month_avg) / last_month_avg) * 100
            if rise > rise_amount:
                rise_amount = rise
                commodity_rise = commodity.name

    # Most volatile market
    volatile_market = PriceEntry.objects.values('market__name').annotate(std=StdDev('price_usd')).order_by('-std').first()
    
    # Data entries this month
    entries_this_month = PriceEntry.objects.filter(date_of_interview__gte=first_day_this_month).count()

    # Sentinel sites (markets) reporting
    distinct_sites = PriceEntry.objects.filter(date_of_interview__gte=first_day_this_month).values('market').distinct().count()

    # Currencies tracked
    currencies = ['zig','usd']
    
    data = {
        'most_expensive': {
            'commodity': max_today.commodity.name if max_today else None,
            'market': max_today.market.name if max_today else None,
            'price': float(max_today.price_usd) if max_today else None,
        },
        'least_expensive': {
            'commodity': min_today.commodity.name if min_today else None,
            'market': min_today.market.name if min_today else None,
            'price': float(min_today.price_usd) if min_today else None,
        },
        'avg_price_this_month': round(avg_price_this_month or 0, 2),
        'monthly_price_change': round(monthly_change, 2),
        'highest_rising_commodity': commodity_rise,
        'most_volatile_market': volatile_market['market__name'] if volatile_market else None,
        'latest_data_date': str(latest_date),
        'entries_this_month': entries_this_month,
        'sites_reporting': distinct_sites,
        'currencies_tracked': currencies,
    }

    # Print the data for debugging
    pprint.pprint(data)
    

    return JsonResponse({
        'most_expensive': {
            'commodity': max_today.commodity.name if max_today else None,
            'market': max_today.market.name if max_today else None,
            'price': float(max_today.price_usd) if max_today else None,
        },
        'least_expensive': {
            'commodity': min_today.commodity.name if min_today else None,
            'market': min_today.market.name if min_today else None,
            'price': float(min_today.price_usd) if min_today else None,
        },
        'avg_price_this_month': round(avg_price_this_month or 0, 2),
        'monthly_price_change': round(monthly_change, 2),
        'highest_rising_commodity': commodity_rise,
        'most_volatile_market': volatile_market['market__name'] if volatile_market else None,
        'latest_data_date': str(latest_date),
        'entries_this_month': entries_this_month,
        'sites_reporting': distinct_sites,
        'currencies_tracked': currencies,
    })

# PROJECT VIEWS
def project_list(request):
    projects = Project.objects.all().order_by('-start_date')
    return render(request, 'projects/project_list.html', {'projects': projects})

def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug)
    return render(request, 'projects/project_detail.html', {'project': project})

# PUBLICATION VIEWS
def publication_list(request):
    publications = Publication.objects.all().order_by('-published_date')
    return render(request, 'publications/publication_list.html', {'publications': publications})

def publication_detail(request, slug):
    publication = get_object_or_404(Publication, slug=slug)
    return render(request, 'publications/publication_detail.html', {'publication': publication})

# EVENT VIEWS



from django.shortcuts import render
from django.http import JsonResponse
from .models import Market

def map_view(request):
    return render(request, 'marker_map.html')

def market_data(request):
    markets = Market.objects.all()
    data = [
        {
            "name": market.name,
            "latitude": market.latitude,
            "longitude": market.longitude,
            "classification": market.classification or "Unknown"
        }
        for market in markets if market.latitude and market.longitude
    ]
    return JsonResponse(data, safe=False)


def event_json(request):
    events = Event.objects.all()
    event_list = [event.to_calendar_event() for event in events]
    return JsonResponse(event_list, safe=False)


def event_list(request):
    events = Event.objects.all().order_by('start_datetime')
    return render(request, 'calendar.html', {'events': events})

def event_detail(request, slug):
    event = get_object_or_404(Event, slug=slug)
    return render(request, 'event-details.html', {'event': event})

# BLOG VIEWS
def blog_list(request):
    blog_list = BlogPost.objects.all().order_by('-published_date')
    paginator = Paginator(blog_list, 3)  # Show 3 blogs per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'blog-list.html', {'page_obj': page_obj})


# Member  VIEWS
def members(request):
    blog_list =MemberOrganisation.objects.all()
    return render(request, 'our-team.html', {'members': blog_list})

def blog_detail(request, slug):
    blog = get_object_or_404(BlogPost, slug=slug)
    return render(request, 'blog-details.html', {'blog': blog})


def members_detail(request, slug):
    members = get_object_or_404(MemberOrganisation, slug=slug)
    return render(request, 'team-details.html', {'member': members})

# TEAM VIEWS
def team_list(request):
    team_members = TeamMember.objects.all()
    return render(request, 'team/team_list.html', {'team_members': team_members})

# TESTIMONIALS VIEWS
def testimonial_list(request):
    testimonials = Testimonial.objects.all()
    return render(request, 'testimonials/testimonial_list.html', {'testimonials': testimonials})

# PARTNER VIEWS
def partner_list(request):
    partners = Partner.objects.all()
    return render(request, 'partners/partner_list.html', {'partners': partners})

def partner_detail(request, slug):
    partner = get_object_or_404(Partner, slug=slug)
    return render(request, 'partners/partner_detail.html', {'partner': partner})

# CONTACT VIEWS
def contact_messages(request):
    messages = ContactMessage.objects.all().order_by('-submitted_at')
    return render(request, 'contacts/contact_messages.html', {'messages': messages})


def index(request):
    latest_blogs = BlogPost.objects.order_by('-published_date')[:3]
    return render(request, 'index.html', {'latest_blogs': latest_blogs})

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login
from django.contrib import messages

from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse

@csrf_exempt
def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            
            if user.is_superuser or user.is_staff:
                return redirect('dashboards')
            else:
                return redirect('/')  # Or redirect to a user-specific page
        else:
            messages.error(request, "Invalid username or password")
    
    return render(request, 'dashboard/authentication/signin/illustration.html')

def charts(request):
    return render(request,'index.html')




def donate(request):
    return render(request,'donate-us.html')

def reports(request):
    return render(request,'dashboard/applications/datatables.html')

def coverage(request):
    return render(request,'coverage.html')


def demo(request):
    return render(request,'demo.html')



def activity(request):
    activities = Activity.objects.all()
    return render(request, 'activities.html', {'activities': activities})


from django.shortcuts import render, redirect
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import ContactMessage  # make sure you import the model

def contact(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone_number = request.POST.get('phone_number')  # optional
        message = request.POST.get('message')

        if not (full_name and email and message):
            messages.error(request, "Please fill in all required fields.")
            return render(request, 'contact-us.html')

        # Save to the ContactMessage model
        ContactMessage.objects.create(
            name=full_name,
            email=email,
            subject=f"Phone: {phone_number}" if phone_number else "Contact Form Submission",
            message=message
        )

        messages.success(request, "Thank you for your message! We'll get back to you soon.")
        return redirect('contact')  # refresh or show success page

    return render(request, 'contact-us.html')



from django.contrib.auth.decorators import login_required
from django.shortcuts import render

def dashboard(request):
    return render(request, 'dashboard/dashboards/sales.html')
def maps(request):
    commodities = Commodity.objects.all()
    
    formatted_commodities = []
    for c in commodities:
        display_name = f"{c.name} - {c.unit}" if c.unit else c.name
        formatted_commodities.append({
            "id": c.id,
            "name": display_name
        })
        
        
    return render(request, "dashboard/applications/maps.html", {"commodities": formatted_commodities})

def logout(request):
    return render(request,'index.html')

def gallery(request):
    images = GalleryImage.objects.all()
    return render(request, 'galleryv2.html', {'images': images})


def events(request):
    all_events = Event.objects.all().order_by('start_datetime')
    paginator = Paginator(all_events, 3)  # 3 events per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'events.html', {'page_obj': page_obj})


def files(request):
    all_files = File.objects.all().order_by('-uploaded_at')
    paginator = Paginator(all_files, 10)  # 10 files per page

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'files.html', {'page_obj': page_obj})

def resourcehub(request):
    return render(request,'faq.html')



def publications(request):
    all_pubs = Publication.objects.all().order_by('-published_date')
    paginator = Paginator(all_pubs, 10)

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'publications.html', {'page_obj': page_obj})

def links(request):
    user_links_qs = UserFileLink.objects.order_by('-linked_at')
    paginator = Paginator(user_links_qs, 10)  # 10 per page

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'links.html', {
        'page_obj': page_obj,
    })


def visit_logs(request):
    visits = SiteVisit.objects.all().order_by('-visited_at')
    return render(request, 'analytics/visit_logs.html', {'visits': visits})


def all_price_data(request):
    entries = PriceEntry.objects.select_related(
        'commodity', 'market', 'enumerator'
    ).all()

    data = []
    for entry in entries:
        data.append({
            "commodity": {
                "name": entry.commodity.name,
                "unit": entry.commodity.unit
            },
            "market": {
                "name": entry.market.name,
                "classification": entry.market.classification,
                "district": entry.market.district,
                "province": entry.market.province,
                "latitude": entry.market.latitude,
                "longitude": entry.market.longitude
            },
            "enumerator": entry.enumerator.name if entry.enumerator else None,
            "date_of_interview": entry.date_of_interview,
            "available": entry.available,
            "price_usd": float(entry.price_usd) if entry.price_usd else None,
            "price_zig": float(entry.price_zig) if entry.price_zig else None
        })

    return JsonResponse(data, safe=False)