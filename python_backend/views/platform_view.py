"""平台管理API路由"""
from typing import List

from fastapi import APIRouter, HTTPException

from controllers.platform_controller import PlatformController
from schemas.common import ErrorCode, ResponseModel
from schemas.platform import PlatformCreate, PlatformUpdate, PlatformResponse

router = APIRouter(tags=["平台管理"])
controller = PlatformController()


@router.get("/platforms", response_model=ResponseModel, summary="获取所有平台")
async def get_platforms():
    """获取所有平台列表"""
    platforms = await controller.get_all_platforms()
    return ResponseModel.success(data={"platforms": platforms})


@router.get("/platforms/{key}", response_model=ResponseModel, summary="获取单个平台")
async def get_platform(key: str):
    """根据key获取平台详情"""
    platform = await controller.get_platform_by_key(key)
    if not platform:
        raise HTTPException(
            status_code=404,
            detail=ResponseModel.error(ErrorCode.NOT_FOUND, "平台不存在")
        )
    return ResponseModel.success(data=platform)


@router.post("/platforms", response_model=ResponseModel, summary="创建/更新平台")
async def create_or_update_platform(data: PlatformCreate):
    """创建或更新平台（存在key则更新）"""
    try:
        existing = await controller.get_platform_by_key(data.key)
        if existing:
            # 更新
            update_data = PlatformUpdate(
                name=data.name,
                url=data.url,
                icon=data.icon,
                is_active=data.is_active,
            )
            result = await controller.update_platform(data.key, update_data)
        else:
            # 创建
            result = await controller.create_platform(data)
        return ResponseModel.success(data=result)
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=ResponseModel.error(ErrorCode.PARAM_ERROR, str(e))
        )


@router.put("/platforms/{key}", response_model=ResponseModel, summary="更新平台")
async def update_platform(key: str, data: PlatformUpdate):
    """更新平台信息"""
    result = await controller.update_platform(key, data)
    if not result:
        raise HTTPException(
            status_code=404,
            detail=ResponseModel.error(ErrorCode.NOT_FOUND, "平台不存在")
        )
    return ResponseModel.success(data=result)


@router.delete("/platforms/{key}", response_model=ResponseModel, summary="删除平台")
async def delete_platform(key: str):
    """删除平台"""
    success = await controller.delete_platform(key)
    if not success:
        raise HTTPException(
            status_code=404,
            detail=ResponseModel.error(ErrorCode.NOT_FOUND, "平台不存在")
        )
    return ResponseModel.success(message="平台已删除")
