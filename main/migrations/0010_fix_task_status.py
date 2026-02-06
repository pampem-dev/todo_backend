# Generated migration

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0008_task_is_uploaded'),
    ]

    operations = [
        # First, check if the old status field exists and drop it if it does
        migrations.RunSQL(
            "ALTER TABLE `task` DROP COLUMN IF EXISTS `status`;",
            reverse_sql=migrations.RunSQL.noop,
        ),
        
        # Add the new status field with Y/N choices
        migrations.AddField(
            model_name='task',
            name='status',
            field=models.CharField(default='N', max_length=1, choices=[('Y', 'Yes'), ('N', 'No')]),
        ),
        
        # Update existing tasks to have status='N' by default
        migrations.RunSQL(
            "UPDATE `task` SET `status` = 'N' WHERE `status` IS NULL OR `status` = '';",
            reverse_sql=migrations.RunSQL.noop,
        ),
    ]
