MODULE dlf_lor_state
    USE dlf_parameter_module, ONLY: rk
    IMPLICIT NONE
    
    PRIVATE
    
    ! 公开所有接口
    PUBLIC :: lor_init
    PUBLIC :: lor_clean
    PUBLIC :: solve_lor_subspace
    PUBLIC :: lor_get_history
    PUBLIC :: lor_set_history
    PUBLIC :: is_lor_initialized
    
    ! 持久化变量 (P: 历史方向, HP: 历史曲率向量)
    REAL(rk), ALLOCATABLE, SAVE :: vec_P(:)
    REAL(rk), ALLOCATABLE, SAVE :: vec_HP(:)
    
    LOGICAL, SAVE :: is_lor_initialized = .FALSE.

CONTAINS

    ! --- 初始化 ---
    SUBROUTINE lor_init(n)
        INTEGER, INTENT(IN) :: n
        INTEGER :: err
        
        IF (is_lor_initialized) CALL lor_clean()
        
        ALLOCATE(vec_P(n), STAT=err)
        ALLOCATE(vec_HP(n), STAT=err)
        
        vec_P = 0.0_rk
        vec_HP = 0.0_rk
        
        is_lor_initialized = .TRUE.
    END SUBROUTINE lor_init

    ! --- 清理 ---
    SUBROUTINE lor_clean()
        IF (ALLOCATED(vec_P)) DEALLOCATE(vec_P)
        IF (ALLOCATED(vec_HP)) DEALLOCATE(vec_HP)
        is_lor_initialized = .FALSE.
    END SUBROUTINE lor_clean

    ! --- 获取历史数据 ---
    SUBROUTINE lor_get_history(P_out, HP_out)
        REAL(rk), INTENT(OUT) :: P_out(:)
        REAL(rk), INTENT(OUT) :: HP_out(:)
        
        ! 简单的防御性检查
        IF (ALLOCATED(vec_P)) THEN
            P_out = vec_P
            HP_out = vec_HP
        ELSE
            P_out = 0.0_rk
            HP_out = 0.0_rk
        END IF
    END SUBROUTINE lor_get_history

    ! --- 保存/更新历史数据 ---
    SUBROUTINE lor_set_history(P_in, HP_in)
        REAL(rk), INTENT(IN) :: P_in(:)
        REAL(rk), INTENT(IN) :: HP_in(:)
        
        IF (ALLOCATED(vec_P)) THEN
            vec_P = P_in
            vec_HP = HP_in
        END IF
    END SUBROUTINE lor_set_history

    ! --- 核心求解器 (调用 LAPACK) ---
    SUBROUTINE solve_lor_subspace(MatH, MatS, coeffs, lambda, success)
        REAL(rk), INTENT(IN)  :: MatH(3,3)
        REAL(rk), INTENT(IN)  :: MatS(3,3)
        REAL(rk), INTENT(OUT) :: coeffs(3)
        REAL(rk), INTENT(OUT) :: lambda
        LOGICAL,  INTENT(OUT) :: success

        REAL(rk) :: A(3,3), B(3,3), W(3), WORK(1024)
        INTEGER  :: INFO, LWORK
        
        A = MatH
        B = MatS
        LWORK = 1024
        
        ! DSYGV: 求解广义特征值问题 Ax = lambda Bx
        CALL DSYGV(1, 'V', 'U', 3, A, 3, B, 3, W, WORK, LWORK, INFO)
        
        IF (INFO /= 0) THEN
            success = .FALSE.
            coeffs = 0.0_rk
            lambda = 0.0_rk
            RETURN
        END IF
        
        ! 提取最小特征值 (W(1)) 及其对应的特征向量
        lambda = W(1)
        coeffs(1:3) = A(1:3, 1)
        success = .TRUE.
    END SUBROUTINE solve_lor_subspace
        
END MODULE dlf_lor_state