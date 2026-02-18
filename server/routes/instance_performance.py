from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from pydantic.networks import IPvAnyAddress
import boto3
from datetime import datetime, timedelta

router = APIRouter()

class PerformanceRequest(BaseModel):
    ip_address: IPvAnyAddress
    time_period: int = Field(ge=5)
    intervals: int = Field(ge=5)
    region_name: str = "us-east-1"

def get_instance_id(ip_adress, region):
    client = boto3.client('ec2', region_name = region)
    response = client.describe_instances(
        Filters=[
            {
                'Name': 'private-ip-address',
                'Values': [
                    str(ip_adress),
                ]
            },
        ],
    )
    reservations = response.get("Reservations", [])
    if not reservations:
        raise HTTPException(status_code=404, detail="Instance not found")

    instances = reservations[0].get("Instances", [])
    if not instances:
        raise HTTPException(status_code=404, detail="Instance not found")

    return instances[0]["InstanceId"]

@router.post("/api/instance_performance")
def get_metrics(req: PerformanceRequest):
    instance_id = get_instance_id(req.ip_address, req.region_name)
    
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
                'Period': int(req.intervals) * 60,
                'Stat': 'Average',
            },
        },
    ],
    StartTime=datetime.utcnow() - timedelta(minutes=int(req.time_period)),
    EndTime=datetime.utcnow(),
    )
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



