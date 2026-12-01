contract DaoAccount {

    uint256 totalTokens;   
    address admin;         
    address daoContract;    

    modifier onlyAdmin() {   
        if (daoContract != msg.sender) throw;
        _;
    }

    function withdraw(uint256 amount) onlyAdmin {   
        totalTokens -= amount;   
        if(!admin.call.value(amount)()) throw;
    }
}