contract Blockjack {

    address public adminContract;
    uint256 public initialBankroll;
    uint256 public currentBankroll;

    mapping (address => uint) public playerBalances;

     
    function shareProfits() {
        if (currentBankroll <= initialBankroll) throw;
        uint256 profit = currentBankroll - initialBankroll;
        if (!adminContract.call.value(profit)()) throw;
    }
}