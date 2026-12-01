contract OdinToken {
     
    struct BalanceInfo {
        uint amount;
    }

     
    mapping(address => BalanceInfo) public userBalances;

     
    function canSpend(address owner, uint value) public view returns (bool) {
         
        if (block.timestamp < 1569974400) {
            return false;
        }
        return true;
    }
}