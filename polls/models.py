import datetime

from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from datetime import timedelta


class Question(models.Model):
    title = models.CharField(max_length=200, verbose_name="Заголовок")
    short_description = models.TextField(verbose_name="Краткое описание", max_length=300)
    full_description = models.TextField(verbose_name="Полное описание")
    image = models.ImageField(upload_to='questions/', blank=True, null=True, verbose_name="Изображение")
    pub_date = models.DateTimeField('Дата публикации', auto_now_add=True)
    lifetime_hours = models.PositiveIntegerField(default=24, verbose_name="Время жизни (в часах)")

    def is_active(self):
        """Возвращает True, если пост ещё активен (не просрочен)"""
        expiration = self.pub_date + timedelta(hours=self.lifetime_hours)
        return timezone.now() <= expiration

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Вопрос"
        verbose_name_plural = "Вопросы"


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    choice_text = models.CharField(max_length=200)
    votes = models.IntegerField(default=0)

    def __str__(self):
        return self.choice_text


class Vote(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    choice = models.ForeignKey(Choice, on_delete=models.CASCADE)
    voted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'question')

    
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    def __str__(self):
        return self.user.username
    


def is_active(self):
    from django.utils import timezone
    from datetime import timedelta
    return timezone.now() <= self.pub_date + timedelta(hours=self.lifetime_hours)
