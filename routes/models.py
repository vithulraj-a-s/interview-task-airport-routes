from django.db import models

class AirportNode(models.Model):
    code = models.CharField(max_length=10, unique=True)
    
    def __str__(self):
        return self.code

class Route(models.Model):
    POSITION_CHOICES = (
        ('left', 'Left'),
        ('right', 'Right'),
    )
    source = models.ForeignKey(AirportNode, on_delete=models.CASCADE, related_name='outgoing_routes')
    destination = models.ForeignKey(AirportNode, on_delete=models.CASCADE, related_name='incoming_routes')
    position = models.CharField(max_length=10, choices=POSITION_CHOICES)
    duration = models.IntegerField(help_text="Duration in kilometers or minutes")

    class Meta:
        unique_together = ('source', 'position') # A node can only have one left and one right child

    def __str__(self):
        return f"{self.source.code} -> {self.destination.code} ({self.position}, {self.duration})"
