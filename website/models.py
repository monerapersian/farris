from django.db import models
import uuid


# --------------------
# دسته‌بندی محصولات
# --------------------
class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="نام دسته‌بندی")
    slug = models.SlugField(unique=True, verbose_name="نامک (Slug)")

    class Meta:
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"

    def __str__(self):
        return self.name


# --------------------
# محصولات
# --------------------
class Product(models.Model):
    title = models.CharField(max_length=200, verbose_name="عنوان محصول")
    slug = models.SlugField(unique=True, verbose_name="نامک (Slug)")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="products", verbose_name="دسته‌بندی")
    description = models.TextField(verbose_name="توضیحات")
    price = models.DecimalField(max_digits=12, decimal_places=0, verbose_name="قیمت (تومان)")
    image = models.ImageField(upload_to="products/", verbose_name="تصویر")
    features = models.TextField(
        "ویژگی‌ها",
        blank=True,
        help_text="ویژگی‌ها را با '|' جدا کنید. حداکثر ۹ ویژگی."
    )
    special = models.BooleanField(default=False, verbose_name="ویژه")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")

    class Meta:
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"
        ordering = ["-created_at"]

    def get_features_list(self):
        """لیست ویژگی‌ها به صورت array"""
        if not self.features:
            return []
        return [f.strip() for f in self.features.split("|") if f.strip()][:9]

    def __str__(self):
        return self.title


class Article(models.Model):
    title = models.CharField(max_length=200, verbose_name="عنوان مقاله")
    slug = models.SlugField(unique=True, verbose_name="نامک (Slug)")
    content = models.TextField(verbose_name="متن کامل مقاله")
    image = models.ImageField(upload_to="articles/", verbose_name="تصویر مقاله")
    special = models.BooleanField(default=False, verbose_name="ویژه")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ انتشار")

    class Meta:
        verbose_name = "مقاله"
        verbose_name_plural = "مقالات"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Course(models.Model):
    title = models.CharField(max_length=200, verbose_name="عنوان آموزش")
    slug = models.SlugField(unique=True, verbose_name="نامک (Slug)")
    video = models.FileField(upload_to="courses/videos/", verbose_name="ویدئو")
    thumbnail = models.ImageField(
        upload_to="courses/thumbnails/",
        verbose_name="تصویر کاور",
        blank=True,
        null=True,
    )
    special = models.BooleanField(default=False, verbose_name="ویژه")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ انتشار")

    class Meta:
        verbose_name = "آموزش"
        verbose_name_plural = "آموزش‌ها"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Order(models.Model):
    full_name = models.CharField(max_length=100, verbose_name="نام و نام خانوادگی")
    phone = models.CharField(max_length=11, verbose_name="شماره تماس")
    address = models.TextField(verbose_name="آدرس")
    total_price = models.DecimalField(max_digits=12, decimal_places=0, verbose_name="جمع فاکتور")
    tracking_code = models.CharField(
        max_length=12,
        unique=True,
        editable=False,
        verbose_name="کد پیگیری"
    )
    is_paid = models.BooleanField(default=False, verbose_name="پرداخت شده")  # ← اضافه کن
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت سفارش")

    def save(self, *args, **kwargs):
        if not self.tracking_code:
            self.tracking_code = str(uuid.uuid4().hex[:12]).upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"سفارش {self.full_name} ({self.tracking_code})"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items", verbose_name="سفارش")
    product_title = models.CharField(max_length=200, verbose_name="نام محصول")
    category = models.CharField(max_length=100, verbose_name="دسته‌بندی")
    price = models.DecimalField(max_digits=12, decimal_places=0, verbose_name="قیمت واحد")
    quantity = models.PositiveIntegerField(default=1, verbose_name="تعداد")

    def __str__(self):
        return f"{self.product_title} (x{self.quantity})"



class AgencyRequest(models.Model):
    full_name = models.CharField(max_length=100, verbose_name="نام و نام خانوادگی")
    phone = models.CharField(max_length=15, verbose_name="شماره تماس")
    city = models.CharField(max_length=50, verbose_name="شهر")
    contacted = models.BooleanField(default=False, verbose_name="تماس گرفته شده")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ارسال")

    def __str__(self):
        return f"{self.full_name} - {self.city}"

class PageView(models.Model):
    class PageType(models.TextChoices):
        GENERAL = "general", "سایر صفحات"
        PRODUCTS = "products", "محصولات"
        ARTICLES = "articles", "مقالات"

    page_type = models.CharField(
        max_length=20,
        choices=PageType.choices,
        verbose_name="نوع صفحه",
        db_index=True,
    )

    path = models.CharField(
        max_length=500,
        verbose_name="آدرس صفحه",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="تاریخ بازدید",
        db_index=True,
    )

    class Meta:
        verbose_name = "بازدید صفحه"
        verbose_name_plural = "بازدیدهای صفحات"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["page_type", "created_at"],
                name="pv_type_created_idx",
            ),
        ]

    def __str__(self):
        return f"{self.get_page_type_display()} - {self.created_at}"


def agency_request_view(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        city = request.POST.get('city', '').strip()

        errors = {}

        # اعتبارسنجی سمت سرور
        if not full_name:
            errors['full_name'] = "نام و نام خانوادگی الزامی است."
        elif not all(ch.isalpha() or ch.isspace() for ch in full_name):
            errors['full_name'] = "فقط حروف مجاز هستند."
        elif len(full_name) > 100:
            errors['full_name'] = "حداکثر طول نام ۱۰۰ کاراکتر است."

        if not phone:
            errors['phone'] = "شماره تماس الزامی است."
        elif not phone.isdigit() or not phone.startswith("0") or len(phone) != 11:
            errors['phone'] = "شماره تماس باید با ۰ شروع شود و ۱۱ رقم باشد."

        if not city:
            errors['city'] = "نام شهر الزامی است."
        elif not all(ch.isalpha() or ch.isspace() for ch in city):
            errors['city'] = "فقط حروف مجاز هستند."
        elif len(city) > 100:
            errors['city'] = "حداکثر طول نام شهر ۱۰۰ کاراکتر است."

        # اگر خطا داشتیم، برگرد با پیغام‌ها
        if errors:
            return render(request, 'includes/agency_modal.html', {'errors': errors, 'full_name': full_name, 'phone': phone, 'city': city})

        # در غیر این صورت، ثبت در دیتابیس
        AgencyRequest.objects.create(full_name=full_name, phone=phone, city=city)
        messages.success(request, "درخواست نمایندگی شما ثبت شد. کارشناسان فریس به زودی با شما تماس خواهند گرفت.")
        return redirect(request.META.get('HTTP_REFERER', '/'))

    return redirect('/')