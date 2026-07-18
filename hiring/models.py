from django.db import models

class Job(models.Model):
    title    = models.CharField(max_length=200)
    company  = models.CharField(max_length=200)
    location = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.title} @ {self.company}"

class Candidate(models.Model):
    name  = models.CharField(max_length=200)
    email = models.EmailField(unique=True)

    def __str__(self):
        return self.name

class Application(models.Model):
    STATUS_CHOICES = [
        ('applied',   'Applied'),
        ('screening', 'Screening'),
        ('interview', 'Interview'),
        ('offer',     'Offer'),
        ('hired',     'Hired'),
        ('rejected',  'Rejected'),
    ]
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    job       = models.ForeignKey(Job, on_delete=models.CASCADE)
    status    = models.CharField(max_length=50, choices=STATUS_CHOICES, default='applied')

    def __str__(self):
        return f"{self.candidate.name} -> {self.job.title} [{self.status}]"