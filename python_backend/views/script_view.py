"""脚本管理API路由"""
from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from controllers.script_controller import ScriptController
from schemas.common import ErrorCode, ResponseModel
from schemas.script import ScriptRunRequest

router = APIRouter(tags=["脚本管理"])
controller = ScriptController()

# 允许的脚本文件扩展名
ALLOWED_EXTENSIONS = {".py"}


@router.get("/scripts", response_model=ResponseModel, summary="获取脚本列表")
async def get_scripts(platform_key: Optional[str] = None):
    """获取脚本列表，可按平台过滤"""
    scripts = await controller.get_scripts(platform_key)
    return ResponseModel.success(data={"scripts": scripts})


@router.get("/scripts/{id}", response_model=ResponseModel, summary="获取单个脚本")
async def get_script(id: int):
    """根据ID获取脚本详情"""
    script = await controller.get_script_by_id(id)
    if not script:
        raise HTTPException(
            status_code=404,
            detail=ResponseModel.error(ErrorCode.NOT_FOUND, "脚本不存在")
        )
    return ResponseModel.success(data=script)


@router.post("/scripts/upload", response_model=ResponseModel, summary="上传脚本")
async def upload_script(
    file: UploadFile = File(...),
    platform_key: str = Form(...),
    description: Optional[str] = Form(None),
):
    """上传自动化脚本"""
    # 检查文件扩展名
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail=ResponseModel.error(ErrorCode.PARAM_ERROR, "文件名不能为空")
        )

    ext = "." + file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=ResponseModel.error(ErrorCode.PARAM_ERROR, "只支持.py文件")
        )

    # 读取文件内容
    content = await file.read()

    try:
        result = await controller.upload_script(
            platform_key=platform_key,
            original_name=file.filename,
            content=content,
            description=description,
        )
        return ResponseModel.success(data=result)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=ResponseModel.error(ErrorCode.SCRIPT_EXEC_FAILED, str(e))
        )


@router.post("/scripts/run", response_model=ResponseModel, summary="运行脚本")
async def run_script(data: ScriptRunRequest):
    """运行指定脚本"""
    result = await controller.run_script(
        script_id=data.script_id,
        platform_key=data.platform_key,
    )

    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail=ResponseModel.error(
                ErrorCode.SCRIPT_EXEC_FAILED,
                result.get("error", "脚本执行失败")
            )
        )

    return ResponseModel.success(data=result)


@router.delete("/scripts/{id}", response_model=ResponseModel, summary="删除脚本")
async def delete_script(id: int):
    """删除脚本"""
    success = await controller.delete_script(id)
    if not success:
        raise HTTPException(
            status_code=404,
            detail=ResponseModel.error(ErrorCode.NOT_FOUND, "脚本不存在")
        )
    return ResponseModel.success(message="脚本已删除")
