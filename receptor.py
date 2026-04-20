import boto3
import os
from fastapi import FastAPI
from fastapi.responses import JSONResponse, HTMLResponse

AWS_REGION   = os.getenv("AWS_REGION", "us-east-1")
DYNAMO_TABLE = os.getenv("DYNAMO_TABLE", "boletines")
S3_BUCKET    = os.getenv("S3_BUCKET", "")

app = FastAPI(title="Receptor de Boletines")


@app.get("/boletines/{boletin_id}")
def obtener_boletin(boletin_id: str, correoElectronico: str):
    dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
    tabla = dynamodb.Table(DYNAMO_TABLE)
    resultado = tabla.get_item(Key={"boletin_id": boletin_id})
    item = resultado.get("Item")

    if not item:
        return JSONResponse(status_code=404, content={"error": "Boletin no encontrado"})

    tabla.update_item(
        Key={"boletin_id": boletin_id},
        UpdateExpression="SET leido = :val",
        ExpressionAttributeValues={":val": True}
    )

    s3 = boto3.client("s3", region_name=AWS_REGION)
    url_imagen = s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": S3_BUCKET, "Key": item["imagen_s3"]},
        ExpiresIn=3600
    )

    html = f"""
    <html>
        <body>
            <h2>{item.get('nombre_boletin', 'Boletin')}</h2>
            <p>{item.get('contenido', '')}</p>
            <img src="{url_imagen}" style="max-width:600px;" />
            <p><a href="{url_imagen}">Ver imagen en S3</a></p>
        </body>
    </html>
    """
    return HTMLResponse(content=html)
