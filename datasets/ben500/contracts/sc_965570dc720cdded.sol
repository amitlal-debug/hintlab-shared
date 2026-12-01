contract DaoAccount {

    uint256 totalTokens;
    address admin;
    uint256 ethPerToken;

    function withdraw(uint256 amount) {
        uint256 ethValue = amount * ethPerToken;
        totalTokens -= ethValue;
        if(!admin.call.value(ethValue)()) throw;
    }
}