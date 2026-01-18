# 🛣️ Road Completion Dashboard

A professional Flask web application for detecting incomplete road segments in videos using blue indicators and visualizing trends in real-time.

## ✨ Features

- **🎥 Video Processing**: Upload and analyze MP4, AVI, and MOV video files
- **🔍 Blue Indicator Detection**: Automatically detects blue markers indicating incomplete road segments
- **📊 Real-time Analytics**: Comprehensive statistics and visualizations
- **📈 Interactive Charts**: Fraction over frames and completion analysis plots
- **📥 Data Export**: Download analysis results as CSV files
- **🎨 Modern UI**: Professional, responsive design with dark theme
- **📱 Mobile Friendly**: Optimized for all device sizes
- **⚡ Fast Processing**: Optimized video processing with frame resizing

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone or download the project**
   ```bash
   git clone <repository-url>
   cd road-completion-dashboard
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:3000`

## 📋 Usage

### Uploading a Video

1. **Drag and Drop**: Simply drag your video file onto the upload area
2. **Click to Browse**: Click the "Choose File" button to select a video
3. **Supported Formats**: MP4, AVI, MOV (Maximum file size: 16MB)

### Understanding the Results

#### Statistics Dashboard
- **Total Frames**: Total number of frames in the video
- **Completed Frames**: Frames with minimal blue indicators (road completed)
- **Incomplete Frames**: Frames with significant blue indicators (road incomplete)
- **Incomplete Percentage**: Percentage of frames showing incomplete road segments
- **First Incomplete Frame**: Frame number where incomplete segments first appear
- **Completion Rate**: Overall completion percentage

#### Visualizations
- **Fraction Over Frames**: Line chart showing blue indicator density over time
- **Completion Analysis**: Bar chart comparing completed vs incomplete frames

#### Data Export
- Click the floating download button to export analysis data as CSV
- CSV contains frame-by-frame analysis results

## 🔧 Technical Details

### Algorithm
The application uses computer vision techniques to detect blue indicators:

1. **Frame Processing**: Each video frame is resized for faster processing
2. **Color Detection**: Blue color ranges are defined for indicator detection
3. **Distance Calculation**: Euclidean distance from target blue colors
4. **Threshold Analysis**: Frames are classified based on blue pixel density
5. **Statistical Analysis**: Comprehensive metrics are calculated

### Configuration
Key parameters can be adjusted in `app.py`:

```python
# Detection settings
tolerance = 20                    # Color tolerance for blue detection
immediate_fraction = 0.05         # Threshold for "completed" classification
frame_resize = 160               # Processing width for performance

# Blue target colors (RGB)
target_high = np.array([141, 169, 205])
target_low = np.array([128, 156, 196])
```

## 🏗️ Project Structure

```
road-completion-dashboard/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/
│   └── index.html        # Main web interface
└── uploads/              # Temporary upload directory (auto-created)
```

## 🎨 UI Features

- **Modern Design**: Dark theme with gradient backgrounds
- **Responsive Layout**: Works on desktop, tablet, and mobile
- **Interactive Elements**: Hover effects and smooth animations
- **Progress Indicators**: Real-time upload and processing feedback
- **Error Handling**: User-friendly error messages and validation
- **Accessibility**: Proper contrast ratios and keyboard navigation

## 🔒 Security Features

- **File Validation**: Type and size checking for uploaded files
- **Secure Filenames**: Automatic sanitization of uploaded filenames
- **Temporary Storage**: Files are automatically cleaned up after processing
- **Error Handling**: Comprehensive error handling and user feedback

## 🚀 Deployment

### Local Development
```bash
python app.py
```

The application will run on `http://localhost:3000`

### Production Deployment
For production deployment, consider using:

1. **Gunicorn** (recommended for production):
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:3000 app:app
   ```

2. **Docker** (containerized deployment):
   ```dockerfile
   FROM python:3.9-slim
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install -r requirements.txt
   COPY . .
   EXPOSE 3000
   CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:3000", "app:app"]
   ```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

If you encounter any issues or have questions:

1. Check the error messages in the browser console
2. Verify your video file format and size
3. Ensure all dependencies are properly installed
4. Check that OpenCV is working correctly

## 🔄 Version History

- **v1.0.0**: Initial release with core functionality
- Video upload and processing
- Blue indicator detection
- Statistical analysis
- Interactive visualizations
- CSV export functionality

---

**Built with ❤️ using Flask, OpenCV, and modern web technologies By Sanjay B**

