contract OdinToken {
    struct AccountBalance {
       uint amount;
    }
    mapping(address => AccountBalance) private userBalances;

    function canSpend(address account, uint value) public view returns (bool) {
         
        if (block.timestamp < 1569974400) {
            return false;
        }
        return true;
    }
}