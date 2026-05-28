from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
import os

router = APIRouter()


from FUNCTION.processor import ImageProcessor
processor = ImageProcessor()

@router.post("/process")
async def process_image(
    image: UploadFile = File(...),
    operation: str = Form(...)
):
    try:
        img_bytes = await image.read()
        
        img = processor.to_opencv(img_bytes)

        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image format")

        methods = {
            'addition': processor.addition,
            'subtraction': processor.subtraction,
            'division': processor.division,
            'complement': processor.complement,
            'lighting': processor.change_lighting,
            'swap_channels': processor.swap_channels,
            'remove_red': processor.remove_red,
            'stretching': processor.histogram_stretching,
            'equalization': processor.histogram_equalization,
            'average': processor.average_filter,
            'laplacian': processor.laplacian_filter,
            'max': processor.max_filter,
            'min': processor.min_filter,
            'median': processor.median_filter,
            'mode': processor.mode_filter,
            'salt_pepper': processor.salt_pepper_removal,
            'gaussian': processor.gaussian_noise_removal,
            'salt_pepper_noise': processor.add_salt_pepper_noise,
            'gaussian_noise': processor.add_gaussian_noise,
            'restore_sp_average': lambda img: processor.salt_pepper_removal(img, 'average'),
            'restore_sp_median': lambda img: processor.salt_pepper_removal(img, 'median'),
            'restore_sp_outlier': lambda img: processor.salt_pepper_removal(img, 'outlier'),
            'restore_g_average_filter': lambda img: processor.gaussian_noise_removal(img, 'average_filter'),
            'restore_g_image_averaging': lambda img: processor.gaussian_noise_removal(img, 'image_averaging'),
            'threshold_basic': processor.basic_global_threshold,
            'threshold_auto': processor.automatic_threshold,
            'threshold_adaptive': processor.adaptive_threshold,
            'sobel': processor.sobel_operator,
            'dilation': processor.dilation,
            'erosion': processor.erosion,
            'opening': processor.opening,
            'internal_boundary': processor.internal_boundary,
            'external_boundary': processor.external_boundary,
            'morph_gradient': processor.morphological_gradient,
            'bee_vision': processor.bee_vision,
            'cat_vision': processor.cat_vision,
            'color_blindness': processor.color_blindness
        }

        if operation not in methods:
            raise HTTPException(status_code=400, detail=f"Operation {operation} not found")

        processed = methods[operation](img)

        result_base64 = processor.to_base64(processed)
        
        return JSONResponse(content={'processed_image': result_base64})

    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(
            status_code=500,
            content={'error': str(e)}
        )
