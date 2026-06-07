from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Constellations(models.Model):
    constellations_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50, null=False, unique=True)
    abbreviation = models.CharField(max_length=50, null=False)

    class Meta:
        db_table = 'constellations'
        verbose_name = 'Созвездие'
        verbose_name_plural = 'Созвездия'

class Stars(models.Model):
    star_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100, null=False)
    constellations_id = models.ForeignKey(Constellations, on_delete=models.PROTECT, null=False, to_field='constellations_id')
    type = models.CharField(max_length=30)
    magnitude = models.DecimalField(max_digits=5, decimal_places=2)
    distance_ly = models.DecimalField(max_digits=10, decimal_places=2)
    notes = models.TextField()

    class Meta:
        db_table = 'stars'
        verbose_name = 'Звезда'
        verbose_name_plural = 'Звёзды'

class Planets(models.Model):
    planet_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100, null=False)
    type = models.CharField(max_length=20, null=False)
    star_id = models.ForeignKey(Stars, on_delete=models.PROTECT, null=False, to_field='star_id')
    mass_earth = models.DecimalField(max_digits=10, decimal_places=3)
    discovery_year = models.IntegerField()
    notes = models.TextField()

    class Meta:
        db_table = 'planets'
        verbose_name = 'Планета'
        verbose_name_plural = 'Планеты'

class Moons(models.Model):
    moon_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100, null=False)
    planet_id = models.ForeignKey(Planets, on_delete=models.PROTECT, null=False, to_field='planet_id')
    diameter_km = models.DecimalField(max_digits=10, decimal_places=1)
    discovery_year = models.IntegerField()
    discovered_by = models.CharField(max_length=100)

    class Meta:
        db_table = 'moons'
        verbose_name = 'Спутник'
        verbose_name_plural = 'Спутники'

class Astronomers(models.Model):
    astronomer_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100, null=False)
    birth_year = models.IntegerField()
    death_year = models.IntegerField()
    nationality = models.CharField(max_length=50)
    known_for = models.TextField()

    class Meta:
        db_table = 'astronomers'
        verbose_name = 'Астроном'
        verbose_name_plural = 'Астрономы'

class Discoveries(models.Model):
    discover_id = models.AutoField(primary_key=True)
    astronomer_id = models.ForeignKey(Astronomers, on_delete=models.PROTECT, null=False, to_field='astronomer_id')
    object_type = models.CharField(max_length=20, null=False)
    object_id = models.IntegerField(null=False)
    discovery_year = models.IntegerField()

    class Meta:
        db_table = 'discoveries'
        verbose_name = 'Открытие'
        verbose_name_plural = 'Открытия'

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    registration_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Профиль {self.user.username}"
    
    class Meta:
        db_table = 'profiles'
        verbose_name = 'Профиль'
        verbose_name_plural = 'Профили'

class ModerationQueue(models.Model):
    STATUS_CHOICES = [
        ('pending', 'На модерации'),
        ('approved', 'Одобрено'),
        ('rejected', 'Отклонено'),
    ]
    
    OBJECT_TYPES = [
        ('star', 'Звезда'),
        ('planet', 'Планета'),
    ]
    
    object_type = models.CharField(max_length=20, choices=OBJECT_TYPES)
    data = models.JSONField()  # Здесь будут все поля объекта
    proposed_by = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    comment = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'moderation_queue'

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'notifications'