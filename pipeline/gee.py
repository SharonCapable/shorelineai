import ee
ee.Authenticate()
ee.Initialize(project='shorelineai-489919')

# Quick test - print a point on Ghana's coast
point = ee.Geometry.Point([-0.9842, 5.1542])  # Near Accra coastline
print("GEE connected successfully:", point.getInfo())