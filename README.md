# Smart Recycling Dashboard Backend

A Flask-based REST API that uses AI to classify recyclable items and automatically decide whether to accept or reject them.

## Features

- **Image Upload & Processing**: Upload images of recyclable items
- **AI Classification**: Uses pre-trained MobileNet for type classification (Plastic, Metal, Paper)
- **Brand Detection**: Simple rule-based brand detection (Pepsi, Dasani, Other)
- **Decision Engine**: Accept items with confidence ≥ 0.8, reject others
- **Database Storage**: SQLite database to store all processed items
- **Statistics API**: Get comprehensive recycling statistics

## Setup

1. **Install Dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**:

   ```bash
   python app.py
   ```

3. **API will be available at**: `http://localhost:5000`

## API Endpoints

### Upload Image

- **POST** `/api/upload`
- **Body**: Form-data with `image` field
- **Response**: Classification results and decision

### List Items

- **GET** `/api/items?page=1&per_page=10`
- **Response**: Paginated list of all processed items

### Get Specific Item

- **GET** `/api/items/<id>`
- **Response**: Details of specific item

### Get Statistics

- **GET** `/api/statistics`
- **Response**: Comprehensive recycling statistics

## Example Usage

### Upload an image:

```bash
curl -X POST -F "image=@bottle.jpg" http://localhost:5000/api/upload
```

### Get statistics:

```bash
curl http://localhost:5000/api/statistics
```

## Database Schema

The `RecyclingItem` model stores:

- `id`: Primary key
- `image_path`: Path to stored image
- `item_type`: Plastic, Metal, or Paper
- `brand`: Pepsi, Dasani, or Other
- `decision`: Accept or Reject
- `confidence`: Overall confidence score (0-1)
- `reasoning`: Human-readable explanation
- `timestamp`: When item was processed

## AI Model Details

- **Type Classification**: Pre-trained MobileNetV2 on ImageNet
- **Brand Detection**: Rule-based approach using filename keywords
- **Decision Logic**: Accept if overall confidence ≥ 0.8, otherwise reject
- **Confidence Calculation**: Average of type and brand confidence scores
