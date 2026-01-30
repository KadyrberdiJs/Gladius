from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.generic import DetailView, ListView
from django.db.models import Q  
from django.core.cache import cache

from parfumes.models import Product, Category, ProductVariant


class CatalogView(ListView):

  model = Product
  template_name = 'parfumes/catalog.html'
  context_object_name = 'parfumes'
  paginate_by = 12

  def get_queryset(self):
      # Optimized query with .only() to fetch only needed fields
      queryset = (
          super().get_queryset()
          .select_related('category')
          .prefetch_related('variants')
          .only(
              'id', 'name', 'slug', 'brand_name', 'price', 
              'discount', 'image', 'is_active', 'category__name', 'category__slug'
          )
      )

      category_slug = self.kwargs.get('category_slug')
      
      if category_slug and category_slug != 'all':
          queryset = queryset.filter(category__slug=category_slug).order_by('brand_name')
        
      sort_by = self.request.GET.get('sort_by')

      # Using elif for better performance (exits early)
      if sort_by == 'relevant':
          queryset = queryset.order_by('brand_name')
      elif sort_by == 'HighestPrice':
          queryset = queryset.order_by('-price')
      elif sort_by == 'LowestPrice':
          queryset = queryset.order_by('price')
      elif sort_by == 'on_sale':
          queryset = queryset.filter(discount__gt=0).order_by('-discount')
      
      search_query = self.request.GET.get('search')

      if search_query:
          queryset = queryset.filter(
            Q(name__icontains=search_query) |
            Q(brand_name__icontains=search_query))
        
      return queryset


  def get_context_data(self, **kwargs):
      context = super().get_context_data(**kwargs)
      category_slug = self.kwargs.get('category_slug')
      context['slug_url'] = category_slug
      
      # Cache category titles (they rarely change)
      category_titles = cache.get('category_titles')
      if category_titles is None:
          category_titles = {
              'all': {'title': 'Все парфюмы', 'page_title': 'Полный каталог ароматов'},
              'universal': {'title': 'Универсальные парфюмы', 'page_title': 'Универсальные ароматы'},
              'men': {'title': 'Мужские парфюмы', 'page_title': 'Мужские ароматы'},
              'women': {'title': 'Женские парфюмы', 'page_title': 'Женские ароматы'},
          }
          cache.set('category_titles', category_titles, 600)  # 10 minutes
      
      if category_slug in category_titles:
          context['title'] = category_titles[category_slug]['title']
          context['page_title'] = category_titles[category_slug]['page_title']

      return context
  

def product_detail(request, product_id):
    parfume = get_object_or_404(Product.objects.prefetch_related('variants'), id=product_id)
    default_variant = parfume.variants.filter(size_ml=10).first()
    context = {
        'parfume': parfume,
        'default_variant': default_variant,
        'variants': parfume.variants.all(),
        'title': f'Gladius - {parfume.name}'
    }

    return render(request, 'parfumes/product.html', context)



def get_variant_price(request, product_id, size_ml):
    try:
        variant = ProductVariant.objects.select_related('product').get(product_id=product_id, size_ml=size_ml)
        product = variant.product
        price = variant.price
        sell_price = variant.sell_price()
        has_discount = bool(product.discount)
        return JsonResponse({
            'price': float(sell_price),
            'original_price': price if has_discount else None,
            'has_discount': has_discount
        })
    except ProductVariant.DoesNotExist:
        return JsonResponse({'error': 'Variant not found'}, status=400)







# class ProductView(DetailView):

#     template_name = 'parfumes/product.html'
#     slug_url_kwarg = 'product_slug'
#     context_object_name = 'parfume'
    
#     def get_object(self, queryset = None):
#         parfume = Product.objects.get(slug=self.kwargs.get(self.slug_url_kwarg))
#         return parfume
    
#     def get_context_data(self, **kwargs):
#         context = super().get_context_data(**kwargs)
#         context['title'] = self.object.name
#         return context
    