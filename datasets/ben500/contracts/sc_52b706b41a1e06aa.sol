contract TokenPool {

    uint public rewardRate = 30;  
    uint public totalFunds = 100;  
    address public tokenFactory;  
    bytes4 tokenCreationSelector;  
    mapping (address => uint) userBalances;  

    function MintTokens() {
        uint mintAmount = totalFunds * (100 - rewardRate) / 100;
        if (!tokenFactory.call.value(mintAmount)(tokenCreationSelector)) throw;
        userBalances[tokenFactory] -= mintAmount;
    }
}