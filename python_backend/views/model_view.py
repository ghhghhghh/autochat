"""大模型管理API路由"""
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query

from controllers.model_controller import ModelController
from schemas.common import ErrorCode, ResponseModel
from schemas.model import ModelCreate, ModelUpdate, ModelResponse, ModelTestRequest

router = APIRouter(tags=["大模型管理"])
controller = ModelController()


@router.get("/models", response_model=ResponseModel, summary="获取所有模型")
async def get_models():
    """获取所有大模型配置"""
    models = await controller.get_all_models()
    return ResponseModel.success(data={"models": models})


@router.get("/models/{id}", response_model=ResponseModel, summary="获取单个模型")
async def get_model(id: int, include_key: Optional[bool] = Query(False, description="是否包含密钥")):
    """根据ID获取模型配置"""
    model = await controller.get_model_by_id(id, include_key=include_key)
    if not model:
        raise HTTPException(
            status_code=404,
            detail=ResponseModel.error(ErrorCode.NOT_FOUND, "模型配置不存在")
        )
    return ResponseModel.success(data=model)


@router.post("/models", response_model=ResponseModel, summary="创建模型")
async def create_model(data: ModelCreate):
    """创建大模型配置"""
    try:
        result = await controller.create_model(data)
        return ResponseModel.success(data={"id": result["id"]})
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=ResponseModel.error(ErrorCode.DB_ERROR, str(e))
        )


@router.put("/models/{id}", response_model=ResponseModel, summary="更新模型")
async def update_model(id: int, data: ModelUpdate):
    """更新大模型配置"""
    result = await controller.update_model(id, data)
    if not result:
        raise HTTPException(
            status_code=404,
            detail=ResponseModel.error(ErrorCode.NOT_FOUND, "模型配置不存在")
        )
    return ResponseModel.success(data=result)


@router.delete("/models/{id}", response_model=ResponseModel, summary="删除模型")
async def delete_model(id: int):
    """删除大模型配置"""
    success = await controller.delete_model(id)
    if not success:
        raise HTTPException(
            status_code=404,
            detail=ResponseModel.error(ErrorCode.NOT_FOUND, "模型配置不存在")
        )
    return ResponseModel.success(message="模型配置已删除")


@router.patch("/models/{id}/default", response_model=ResponseModel, summary="设置默认模型")
async def set_default_model(id: int):
    """设置为默认模型"""
    result = await controller.set_default(id)
    if not result:
        raise HTTPException(
            status_code=404,
            detail=ResponseModel.error(ErrorCode.NOT_FOUND, "模型配置不存在")
        )
    return ResponseModel.success(data=result, message="已设置为默认模型")


@router.post("/models/test", response_model=ResponseModel, summary="测试模型连接")
async def test_model_connection(data: ModelTestRequest):
    """测试大模型配置是否能正常连接"""
    try:
        result = await controller.test_connection(data)
        if result["success"]:
            return ResponseModel.success(data=result, message="连接测试成功")
        else:
            return ResponseModel.error(ErrorCode.MODEL_CALL_FAILED, result.get("message", "连接测试失败"))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=ResponseModel.error(ErrorCode.MODEL_CALL_FAILED, str(e))
        )


@router.post("/models/{id}/test", response_model=ResponseModel, summary="测试已保存模型连接")
async def test_saved_model_connection(id: int):
    """测试已保存的大模型配置是否能正常连接"""
    try:
        result = await controller.test_saved_connection(id)
        if result["success"]:
            return ResponseModel.success(data=result, message="连接测试成功")
        else:
            return ResponseModel.error(ErrorCode.MODEL_CALL_FAILED, result.get("message", "连接测试失败"))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=ResponseModel.error(ErrorCode.MODEL_CALL_FAILED, str(e))
        )
