from datetime import datetime
from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from model import MemberORM, PointHistoryORM, RoleORM
from middle.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from schema.memberSchema import (
    MemberCreate,
    MemberLogin,
    MemberRegister,
    MemberUpdate,
    MemberResponse,
)
from service.pointService import point_service


class MemberService:
    """会员业务逻辑层服务（SQLAlchemy + JWT + bcrypt 加密版）"""

    def init_default_data(self, db: Session):
        """如果数据库为空，初始化演示账号及默认管理员角色（密码已加密）"""
        admin_role = db.query(RoleORM).filter(RoleORM.name == "超级管理员").first()
        if not admin_role:
            admin_role = RoleORM(
                name="超级管理员",
                permissions=["admin", "Vipuser"],
                description="系统默认超级管理员角色",
                is_active=True,
            )
            db.add(admin_role)
            db.flush()

        if db.query(MemberORM).count() == 0:
            default_users = [
                MemberORM(
                    username="admin",
                    nickname="系统管理员",
                    email="admin@example.com",
                    phone="13800000000",
                    password=hash_password("adminpassword"),
                    is_active=True,
                    role=admin_role.id,
                )
            ]
            db.add_all(default_users)
        else:
            admin_user = (
                db.query(MemberORM).filter(MemberORM.username == "admin").first()
            )
            if admin_user and admin_user.role is None:
                admin_user.role = admin_role.id

        db.commit()
        point_service.get_setting(db)

    def _check_unique(
        self,
        db: Session,
        username: str,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        exclude_id: Optional[int] = None,
    ):
        """校验用户名、邮箱和手机号是否已在数据库中存在"""
        user_query = db.query(MemberORM).filter(MemberORM.username == username)
        if exclude_id is not None:
            user_query = user_query.filter(MemberORM.id != exclude_id)
        if user_query.first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"用户名 '{username}' 已经存在",
            )

        if email:
            email_query = db.query(MemberORM).filter(MemberORM.email == email)
            if exclude_id is not None:
                email_query = email_query.filter(MemberORM.id != exclude_id)
            if email_query.first():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"邮箱 '{email}' 已被其他账号绑定",
                )

        if phone:
            phone_query = db.query(MemberORM).filter(MemberORM.phone == phone)
            if exclude_id is not None:
                phone_query = phone_query.filter(MemberORM.id != exclude_id)
            if phone_query.first():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"手机号 '{phone}' 已被其他账号绑定",
                )

    def login(self, db: Session, data: MemberLogin) -> dict:
        """会员登录：从数据库校验用户名与加密密码，签发 JWT Token"""
        target_member = (
            db.query(MemberORM)
            .filter(
                or_(MemberORM.username == data.account, MemberORM.phone == data.account)
            )
            .first()
        )

        if not target_member or not verify_password(
            data.password, target_member.password
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户名或密码错误",
            )
        if not target_member.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="账号已被禁用，请联系管理员",
            )

        # 签发无状态 JWT Token（带过期时间）
        token = create_access_token(
            {"sub": str(target_member.id), "username": target_member.username}
        )
        return {
            "token": token,
            "token_type": "bearer",
            "user": MemberResponse.model_validate(target_member),
        }

    def get_user_by_token(self, db: Session, token: str) -> MemberResponse:
        """解析 JWT Token 并从数据库查询当前会员信息"""
        payload = decode_access_token(token)
        member_id = payload.get("sub")
        if not member_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的认证凭据 (Token)",
            )

        member = db.query(MemberORM).filter(MemberORM.id == int(member_id)).first()
        if not member:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="未登录或账号已被注销",
            )
        if not member.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="账号已被禁用，请联系管理员",
            )
        return MemberResponse.model_validate(member)

    def register(self, db: Session, data: MemberRegister) -> MemberResponse:
        """会员自主注册（密码加密入库，并在同一事务内发放注册与推荐积分）"""
        self._check_unique(
            db, username=data.username, email=data.email, phone=data.phone
        )

        referrer = None
        if data.addUserId is not None and data.addUserId > 0:
            referrer = (
                db.query(MemberORM)
                .filter(MemberORM.id == data.addUserId, MemberORM.is_active == True)
                .first()
            )
            if not referrer:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"推荐人ID '{data.addUserId}' 不存在或已被禁用",
                )

        new_member = MemberORM(
            username=data.username,
            password=hash_password(data.password),
            nickname=data.nickname or data.username,
            email=data.email,
            phone=data.phone,
            is_active=True,
            addUserId=referrer.id if referrer else 0,
            point=0,
        )

        try:
            db.add(new_member)
            db.flush()  # 提前获取自增ID，但先不提交事务

            setting = point_service.get_setting(db, auto_commit=False)
            if setting.is_enabled:
                if setting.register_bonus > 0:
                    point_service.change_points(
                        db,
                        user_id=new_member.id,
                        amount=setting.register_bonus,
                        remark="新会员注册赠送",
                    )
                if referrer:
                    if setting.referral_bonus > 0:
                        point_service.change_points(
                            db,
                            user_id=referrer.id,
                            amount=setting.referral_bonus,
                            remark=f"推荐新会员 {new_member.username} 注册奖励",
                        )
                    if setting.invitee_bonus > 0:
                        point_service.change_points(
                            db,
                            user_id=new_member.id,
                            amount=setting.invitee_bonus,
                            remark=f"受会员 {referrer.username} 邀请额外奖励",
                        )

            db.commit()
            db.refresh(new_member)
        except Exception:
            db.rollback()
            raise

        return MemberResponse.model_validate(new_member)

    def _validate_role(self, db: Session, role_id: Optional[int]):
        """校验角色ID是否存在"""
        if role_id is None:
            return
        role = db.query(RoleORM).filter(RoleORM.id == role_id).first()
        if not role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"角色ID '{role_id}' 不存在",
            )

    def create(
        self,
        db: Session,
        data: MemberCreate,
        login_member: Optional[MemberResponse] = None,
    ) -> MemberResponse:
        """管理员/后台添加会员（密码加密后写入数据库）"""
        add_user_id = data.addUserId
        if login_member and not add_user_id:
            add_user_id = login_member.id
        self._check_unique(
            db, username=data.username, email=data.email, phone=data.phone
        )
        self._validate_role(db, data.role)
        new_member = MemberORM(
            username=data.username,
            password=hash_password(data.password),
            nickname=data.nickname or data.username,
            email=data.email,
            phone=data.phone,
            is_active=data.is_active,
            addUserId=add_user_id,
            role=data.role,
        )
        db.add(new_member)
        db.commit()
        db.refresh(new_member)
        return MemberResponse.model_validate(new_member)

    def update(self, db: Session, member_id: int, data: MemberUpdate) -> MemberResponse:
        """编辑/更新数据库中的会员信息（若传了新密码则重新加密）"""
        member = db.query(MemberORM).filter(MemberORM.id == member_id).first()
        if not member:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"会员ID '{member_id}' 不存在",
            )

        if data.email is not None and data.email != member.email:
            self._check_unique(
                db,
                username=member.username,
                email=data.email,
                exclude_id=member_id,
            )
            member.email = data.email

        if data.phone is not None and data.phone != member.phone:
            self._check_unique(
                db,
                username=member.username,
                phone=data.phone,
                exclude_id=member_id,
            )
            member.phone = data.phone

        if data.nickname is not None:
            member.nickname = data.nickname
        if data.password is not None:
            member.password = hash_password(data.password)
        if data.is_active is not None:
            member.is_active = data.is_active
        if data.addUserId is not None:
            member.addUserId = data.addUserId
        if data.role is not None:
            self._validate_role(db, data.role)
            member.role = data.role

        member.updated_at = datetime.now()
        db.commit()
        db.refresh(member)
        return MemberResponse.model_validate(member)

    def delete(self, db: Session, member_id: int) -> dict:
        """从数据库删除会员"""
        member = db.query(MemberORM).filter(MemberORM.id == member_id).first()
        if not member:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"会员ID '{member_id}' 不存在",
            )
        username = member.username
        db.query(PointHistoryORM).filter(PointHistoryORM.user_id == member_id).delete()
        db.delete(member)
        db.commit()
        return {"id": member_id, "username": username, "message": "会员删除成功"}

    def get_by_id(self, db: Session, member_id: int) -> MemberResponse:
        """根据ID从数据库获取会员详情"""
        member = db.query(MemberORM).filter(MemberORM.id == member_id).first()
        if not member:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"会员ID '{member_id}' 不存在",
            )
        return MemberResponse.model_validate(member)

    def get_list(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 10,
        keyword: Optional[str] = None,
    ) -> List[MemberResponse]:
        """从数据库分页查询会员列表（支持关键词搜索，排除所有管理员角色）"""
        query = db.query(MemberORM)
        query = query.filter(
            or_(MemberORM.role.is_(None), MemberORM.role != 1)
        )
        if keyword:
            like_pattern = f"%{keyword}%"
            query = query.filter(
                or_(
                    MemberORM.username.like(like_pattern),
                    MemberORM.nickname.like(like_pattern),
                    MemberORM.phone.like(like_pattern),
                )
            )
        members = query.order_by(MemberORM.id.desc()).offset(skip).limit(limit).all()
        return [MemberResponse.model_validate(m) for m in members]


# 单例服务对象
member_service = MemberService()
