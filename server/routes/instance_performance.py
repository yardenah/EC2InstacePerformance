from fastapi import APIRouter
from pydantic import BaseModel
import boto3
from datetime import datetime, timedelta


router = APIRouter()

class PerformanceRequest(BaseModel):
    ip_address: str
    time_period: int
    intervals: int
    region_name: str = "us-east-1"

def get_instance_id(ip_adress):
    client = boto3.client('ec2')
    response = client.describe_instances(
        Filters=[
            {
                'Name': 'private-ip-address',
                'Values': [
                    ip_adress,
                ]
            },
        ],
    )
    instanceId = response['Reservations'][0]['Instances'][0]['InstanceId']
    return instanceId

@router.post("/api/instance_performance")
def get_metrics(req: PerformanceRequest):
    
    instance_id = get_instance_id(req.ip_address)
    client = boto3.client('cloudwatch', region_name=req.region_name)

    response = client.get_metric_data(
    MetricDataQueries=[
        {
            'Id': 'cpu_utilization',
            'MetricStat': {
                'Metric': {
                    'Namespace': 'AWS/EC2',
                    'MetricName': 'CPUUtilization',
                    'Dimensions': [{'Name': 'InstanceId', 'Value': instance_id}]
                },
                'Period': int(req.intervals),
                'Stat': 'Average',
            },
        },
    ],
    StartTime=datetime.utcnow() - timedelta(minutes=int(req.time_period)),
    EndTime=datetime.utcnow(),
    )
    print('----------------------------------')
    for data in response['MetricDataResults']:
        print(f"Metric: {data['Id']}, Values: {data['Values']}")
    return {
        "cpu": [
            {
                "timestamp": ts.isoformat(),
                "value": val
            }
            for ts, val in zip(
                response["MetricDataResults"][0]["Timestamps"],
                response["MetricDataResults"][0]["Values"]
            )
        ]
    }



