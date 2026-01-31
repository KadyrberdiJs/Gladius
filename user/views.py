from django.contrib.auth.decorators import login_required
from django.contrib import auth, messages
from django.db.models import Sum
from django.http import HttpResponseRedirect
from django.shortcuts import redirect, render
from django.contrib.auth.views import LoginView
from django.views.generic import CreateView, TemplateView, UpdateView
from django.urls import reverse, reverse_lazy
from django.db.models import Sum, F, ExpressionWrapper, DecimalField
from order.models import Order
from user.forms import ProfileForm, UserLoginForm, UserRegisterForm
from django.contrib.auth.mixins import LoginRequiredMixin



class UserLoginView(LoginView):
  template_name = 'user/login.html'
  form_class = UserLoginForm

  def get_success_url(self):
        redirect_page = self.request.POST.get('next', None)
        if redirect_page and redirect_page != reverse('user:logout'):
            return redirect_page
        return reverse_lazy('main:index')
    
  def form_valid(self, form):
      user = form.get_user()

      if user:
        auth.login(self.request, user)

        messages.success(self.request, f'{user.username}, siz hasaba girdiňiz')
        
        return HttpResponseRedirect(self.get_success_url())
  
  def get_context_data(self, **kwargs):
      context = super().get_context_data(**kwargs)
      context["title"] = 'Gladius - Içeri girmek'
      return context


class UserRegisterView(CreateView):
   template_name = 'user/registration.html'
   form_class = UserRegisterForm
   success_url = reverse_lazy('user:profile')

   def form_valid(self, form):
       
       user = form.instance

       if user:
          form.save()
          auth.login(self.request, user)
        
       messages.success(self.request, f'{user.username}, siz üstünlikli hasaba alyndyňyz')

       return HttpResponseRedirect(self.success_url)
   
   def get_context_data(self, **kwargs):
       context = super().get_context_data(**kwargs)
       context["title"] = 'Gladius - Hasaba alynmak'
       return context


class UserProfileView(LoginRequiredMixin,UpdateView,):
   template_name = 'user/profile.html'
   form_class = ProfileForm
   success_url = reverse_lazy("user:profile")

   def get_object(self, queryset = None):
      return self.request.user
   
   def form_valid(self, form):
       messages.success(self.request, 'Profil üstünlikli täzelendi')
       return super().form_valid(form)
   
   def form_invalid(self, form):
       messages.error(self.request, 'Ýalňyşlyk ýüze çykdy')
       return super().form_invalid(form)
   
   def get_context_data(self, **kwargs):
       context = super().get_context_data(**kwargs)

       user = self.request.user

       # OPTIMIZED: Use annotate to calculate totals in database (1 query instead of N+1!)
       orders = Order.objects.filter(user=user).annotate(
           total_quantity=Sum('orderitem__quantity'),
           total_price=Sum(
               ExpressionWrapper(
                   F('orderitem__price') * F('orderitem__quantity'), 
                   output_field=DecimalField()
               )
           )
       ).order_by('-created_timestamp').values(
           'id', 'created_timestamp', 'total_quantity', 'total_price', 'status'
       )

       # Convert to list (already optimized, no Python loops needed)
       orders_data = [
           {
               'id': order['id'],
               'created_timestamp': order['created_timestamp'],
               'total_quantity': order['total_quantity'] or 0,
               'total_price': order['total_price'] or 0,
               'status': order['status'],
           }
           for order in orders
       ]
        
       context["title"] = 'Gladius - Şahsy otag'
       context["orders_data"] = orders_data
       return context


@login_required
def logout(request):
   auth.logout(request)
   messages.success(request, 'Siz hasapdan üstünlikli çykdyňyz')
   return redirect(reverse('main:index'))